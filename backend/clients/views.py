from rest_framework import generics

from .models import Client
from .serializers import ClientSerializer


class ClientListCreateView(generics.ListCreateAPIView):
	queryset = Client.objects.all().order_by('name')
	serializer_class = ClientSerializer


class ClientDetailView(generics.RetrieveUpdateDestroyAPIView):
	queryset = Client.objects.all()
	serializer_class = ClientSerializer
