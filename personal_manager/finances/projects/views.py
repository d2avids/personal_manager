from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.urls import reverse_lazy
from finances.projects.forms import ProjectForm

from finances.models import Project


class ProjectListView(ListView):
    template_name = 'finances/projects/projects.html'
    model = Project
    context_object_name = 'project'
    extra_context = {
        'title': _('Projects')
    }
    paginate_by = 10

    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user)


class AddProjectView(CreateView):
    template_name = 'finances/projects/add_edit_project.html'
    form_class = ProjectForm
    model = Project
    context_object_name = 'project'
    success_url = reverse_lazy('finances:projects:list')
    extra_context = {
        'title': _('Add Project')
    }

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class AddProjectFormView(AddProjectView):
    template_name = 'finances/projects/project_form.html'
    success_url = reverse_lazy('finances:transactions:list')
    extra_context = {
        'title': _('Add Project')
    }

    def get(self, request, *args, **kwargs):
        form_html = render_to_string(self.template_name, {'form': self.get_form()}, request=request)
        return JsonResponse({
            'success': True,
            'form_html': form_html,
        })

    def form_valid(self, form):
        form.instance.user = self.request.user
        self.object = form.save()
        return JsonResponse({
            'success': True,
            'redirect_url': self.success_url
        })

    def form_invalid(self, form):
        form_html = render_to_string(self.template_name, {'form': form}, request=self.request)
        return JsonResponse({'success': False, 'form_html': form_html})


class EditProjectView(UpdateView):
    template_name = 'finances/projects/add_edit_project.html'
    form_class = ProjectForm
    model = Project
    context_object_name = 'project'
    success_url = reverse_lazy('finances:projects:list')
    extra_context = {
        'title': _('Edit Project')
    }

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_object(self, queryset=None):
        return get_object_or_404(Project, user=self.request.user, id=self.kwargs.get('project_id'))


class DeleteProjectView(DeleteView):
    template_name = 'finances/projects/delete_project.html'
    model = Project
    context_object_name = 'project'
    success_url = reverse_lazy('finances:projects:list')
    extra_context = {
        'title': _('Delete Project')
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Project, user=self.request.user, pk=self.kwargs.get('project_id'))


class ProjectOverviewView(ListView):
    template_name = 'finances/projects/projects_overview.html'
    model = Project
    context_object_name = 'projects'
    extra_context = {
        'title': _('Projects Overview')
    }
