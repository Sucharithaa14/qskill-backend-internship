from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Job, Application


class JobSerializer(serializers.ModelSerializer):
    posted_by = serializers.StringRelatedField(read_only=True)
    applications_count = serializers.SerializerMethodField()

    class Meta:
        model  = Job
        fields = [
            'id', 'title', 'company', 'location', 'job_type',
            'description', 'requirements', 'salary',
            'is_active', 'posted_by', 'applications_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'posted_by', 'created_at', 'updated_at']

    def get_applications_count(self, obj):
        return obj.applications.count()


class ApplicationSerializer(serializers.ModelSerializer):
    applicant  = serializers.StringRelatedField(read_only=True)
    job_title  = serializers.CharField(source='job.title', read_only=True)
    company    = serializers.CharField(source='job.company', read_only=True)
    job_location = serializers.CharField(source='job.location', read_only=True)

    class Meta:
        model  = Application
        fields = [
            'id', 'job', 'job_title', 'company', 'job_location',
            'applicant', 'cover_letter', 'resume_link',
            'status', 'applied_at', 'updated_at',
        ]
        read_only_fields = ['id', 'applicant', 'status', 'applied_at', 'updated_at']
