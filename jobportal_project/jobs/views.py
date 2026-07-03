from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.db.models import Q

from .models import Job, Application
from .serializers import JobSerializer, ApplicationSerializer


# ─────────────────────────────────────────────
#  JOBS — List / Search / Create
# ─────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def job_list_create(request):
    """
    GET  /api/jobs/          – list all active jobs; search with ?q=keyword
                               filter: ?location=  ?job_type=  ?company=
    POST /api/jobs/          – post a new job listing
    """
    if request.method == 'GET':
        jobs = Job.objects.filter(is_active=True)

        # keyword search across title, company, description, location
        q = request.query_params.get('q')
        if q:
            jobs = jobs.filter(
                Q(title__icontains=q) |
                Q(company__icontains=q) |
                Q(description__icontains=q) |
                Q(location__icontains=q)
            )

        # individual filters
        location = request.query_params.get('location')
        if location:
            jobs = jobs.filter(location__icontains=location)

        job_type = request.query_params.get('job_type')
        if job_type:
            jobs = jobs.filter(job_type=job_type)

        company = request.query_params.get('company')
        if company:
            jobs = jobs.filter(company__icontains=company)

        serializer = JobSerializer(jobs, many=True)
        return Response({'count': jobs.count(), 'jobs': serializer.data})

    # POST – create job
    serializer = JobSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(posted_by=request.user)
        return Response({
            'message': 'Job posted successfully.',
            'job': serializer.data,
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def job_detail(request, pk):
    """
    GET    /api/jobs/<id>/   – view a single job
    PUT    /api/jobs/<id>/   – update (only by poster)
    PATCH  /api/jobs/<id>/   – partial update (only by poster)
    DELETE /api/jobs/<id>/   – delete (only by poster)
    """
    try:
        job = Job.objects.get(pk=pk)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(JobSerializer(job).data)

    # write operations — only the poster can modify/delete
    if job.posted_by != request.user:
        return Response({'error': 'Permission denied. Only the job poster can modify this listing.'},
                        status=status.HTTP_403_FORBIDDEN)

    if request.method in ('PUT', 'PATCH'):
        serializer = JobSerializer(job, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid():
            serializer.save()
            return Response({'message': 'Job updated.', 'job': serializer.data})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    job.delete()
    return Response({'message': 'Job listing deleted.'}, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
#  APPLICATIONS — Apply / List / Delete
# ─────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def apply_for_job(request, pk):
    """
    POST /api/jobs/<id>/apply/   – apply for a job
    """
    try:
        job = Job.objects.get(pk=pk, is_active=True)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found or no longer active.'}, status=status.HTTP_404_NOT_FOUND)

    # prevent applying to own job
    if job.posted_by == request.user:
        return Response({'error': 'You cannot apply to your own job listing.'}, status=status.HTTP_400_BAD_REQUEST)

    # prevent duplicate application
    if Application.objects.filter(job=job, applicant=request.user).exists():
        return Response({'error': 'You have already applied for this job.'}, status=status.HTTP_400_BAD_REQUEST)

    serializer = ApplicationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(job=job, applicant=request.user)
        return Response({
            'message': f'Successfully applied for "{job.title}" at {job.company}.',
            'application': serializer.data,
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_applications(request):
    """
    GET /api/applications/   – list all jobs the current user has applied to
                               filter: ?status=applied|reviewed|shortlisted|rejected|hired
    """
    applications = Application.objects.filter(applicant=request.user)

    app_status = request.query_params.get('status')
    if app_status:
        applications = applications.filter(status=app_status)

    serializer = ApplicationSerializer(applications, many=True)
    return Response({'count': applications.count(), 'applications': serializer.data})


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_application(request, pk):
    """
    DELETE /api/applications/<id>/   – withdraw/delete an application
    """
    try:
        application = Application.objects.get(pk=pk, applicant=request.user)
    except Application.DoesNotExist:
        return Response({'error': 'Application not found.'}, status=status.HTTP_404_NOT_FOUND)

    job_title = application.job.title
    application.delete()
    return Response({'message': f'Application for "{job_title}" withdrawn successfully.'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def job_applications(request, pk):
    """
    GET /api/jobs/<id>/applications/  – view all applicants for a job (poster only)
    """
    try:
        job = Job.objects.get(pk=pk, posted_by=request.user)
    except Job.DoesNotExist:
        return Response({'error': 'Job not found or permission denied.'}, status=status.HTTP_404_NOT_FOUND)

    applications = job.applications.all()
    serializer = ApplicationSerializer(applications, many=True)
    return Response({'job': job.title, 'count': applications.count(), 'applications': serializer.data})
