from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import Paragraph, Spacer, SimpleDocTemplate
from reportlab.lib.units import inch

from django.contrib import messages

from accounts.models import Userprofile

from .models import Group, GroupMembership, DiscussionThread

from .forms import GroupForm, DiscussionThreadForm, DiscussionReplyForm

# Create your views here.
def groups_view(request):
    groups = Group.objects.all().filter(is_private=False).order_by('-created_at')[:10]

    return render(request, 'groups/groups.html', {
        'groups': groups,
    })

@login_required
def create_group(request):
    form_title = "Create Group"
    if request.method == 'POST':
        form = GroupForm(request.POST)
        if form.is_valid():
            group = form.save()

            profile = request.user.profile
            GroupMembership.objects.create(
                user=profile,
                group=group,
                role="group_leader"
            )

            return redirect('groups:groups_view')
    else:
        form = GroupForm()

    return render(request, 'groups/create_group.html', {
        'form': form,
        'form_title': form_title
        })

@login_required
def edit_group(request, uuid): 
    form_title = "Edit Group"
    group = get_object_or_404(Group, uuid=uuid)

    if request.method == 'POST':
        form = GroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            return redirect('groups:group_details', uuid=uuid)
    else:
        form = GroupForm(instance=group)

    return render(request, 'groups/create_group.html', {
        'form': form,
        'group': group,
        'form_title': form_title
    })

@login_required
def group_details(request, uuid):
    group = get_object_or_404(Group, uuid=uuid)

    # Default assumption
    is_leader = False

    try:
        membership = GroupMembership.objects.get(user=request.user.profile, group=group)
        if membership.role == "group_leader":
            is_leader = True
    except GroupMembership.DoesNotExist:
        pass

    return render(request, "groups/group_details.html", {
        "group": group,
        "is_leader": is_leader,
    })

@login_required
def join_group(request, uuid):
    group = get_object_or_404(Group, uuid=uuid)

    profile = request.user.profile
    GroupMembership.objects.create(
        user=profile,
        group=group,
        role="member"
    )

    messages.success(request, f"You have successfully joined { group }.")

    return redirect('groups:group_details', uuid=uuid)

@login_required
def leave_group(request, uuid):
    group = Group.objects.get(uuid=uuid)

    profile = request.user.profile
    membership = GroupMembership.objects.get(user=profile, group=group)
    
    if membership.role == 'group_leader':
        messages.error(request, "You are the group leader and cannot leave the group.")
        return redirect('groups:group_details', uuid=uuid)

    membership.delete()
    messages.success(request, f"You have successfully left { group }.")

    return redirect('groups:group_details', uuid=uuid)

@login_required
def remove_member(request, group_uuid, user_uuid):
    group = Group.objects.get(uuid=group_uuid)
    user = Userprofile.objects.get(id=user_uuid)

    membership = GroupMembership.objects.get(user=user, group=group)
    membership.delete()

    messages.success(request, f"You have successfully removed { user } from { group }.")

    return redirect('groups:group_details', uuid=group_uuid)

def search_groups(request):
    query = request.GET.get("q", "").strip()
    groups = []

    if query:
        # First check if query matches a private group link
        private_match = Group.objects.filter(is_private=True, link=query).first()
        my_groups = request.user.profile.groups.all().exclude(is_private=True)

        if private_match:
            groups = [private_match]
        elif my_groups:
            groups = my_groups.filter(
                Q(name__icontains=query) | Q(description__icontains=query)
            )
        else:
            # Otherwise search only public groups
            groups = Group.objects.filter(
                Q(is_private=False) &
                Q(name__icontains=query) | Q(description__icontains=query)
            )

    return render(request, "groups/search_groups.html", {
        "groups": groups,
        "query": query
    })

@login_required
def regenerate_link(request, uuid):
    group = get_object_or_404(Group, uuid=uuid)

    # Check if user is the group leader
    membership = GroupMembership.objects.filter(user=request.user.profile, group=group).first()
    if membership and membership.role == "group_leader":
        group.regenerate_link()

    return redirect("groups:group_details", uuid=group.uuid)

def discussion_board(request, group_uuid):
    group = get_object_or_404(Group, uuid=group_uuid)
    threads = group.threads.all()

    if request.user.profile not in group.members.all():
        messages.error(request, "You are not a member of this group.")
        return redirect('groups:group_details', uuid=group_uuid)

    if request.method == 'POST':
        form = DiscussionThreadForm(request.POST)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.group = group
            thread.user = request.user.profile
            thread.save()
            return redirect('groups:discussion_board', group_uuid=group.uuid)
    else:
        form = DiscussionThreadForm()

    return render(request, 'groups/discussion_board.html', {
        'group': group,
        'threads': threads,
        'form': form,
    })


def thread_detail(request, group_uuid, thread_uuid):
    group = get_object_or_404(Group, uuid=group_uuid)
    thread = get_object_or_404(DiscussionThread, uuid=thread_uuid, group=group)
    replies = thread.replies.all()

    if request.method == 'POST':
        form = DiscussionReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.thread = thread
            reply.user = request.user.profile
            reply.save()
            return redirect('groups:thread_detail', group_uuid=group.uuid, thread_uuid=thread.uuid)
    else:
        form = DiscussionReplyForm()

    return render(request, 'groups/thread_detail.html', {
        'group': group,
        'thread': thread,
        'replies': replies,
        'form': form,
    })

def generate_group_report(request, uuid):
    group = get_object_or_404(Group, uuid=uuid)

    # Only leader allowed
    if group.created_by != request.user.profile:
        return HttpResponse("Not authorized.", status=403)

    # Prepare HTTP response
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{group.name}_Report.pdf"'

    # PDF structure
    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = styles["Title"]
    title_style.alignment = TA_CENTER
    story.append(Paragraph(f"{group.name} – Group Report", title_style))
    story.append(Spacer(1, 0.3 * inch))

    # Group Info
    story.append(Paragraph(f"<b>Description:</b> {group.description or 'No description.'}", styles["BodyText"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph(f"<b>Created At:</b> {group.created_at}", styles["BodyText"]))
    story.append(Paragraph(f"<b>Privacy:</b> {'Private' if group.is_private else 'Public'}", styles["BodyText"]))
    story.append(Spacer(1, 0.3 * inch))

    # Members
    story.append(Paragraph("<b>Members</b>", styles["Heading2"]))
    for m in group.groupmembership_set.all():
        story.append(Paragraph(f"- {m.user.user.get_full_name()} ({m.get_role_display()})", styles["BodyText"]))

    story.append(Spacer(1, 0.3 * inch))

    # Tasks Section
    story.append(Paragraph("<b>Tasks</b>", styles["Heading2"]))

    tasks = group.tasks.all()
    completed_tasks = tasks.filter(is_completed=True).count()

    story.append(Paragraph(f"Total Tasks: {tasks.count()}", styles["BodyText"]))
    story.append(Paragraph(f"Completed Tasks: {completed_tasks}", styles["BodyText"]))
    story.append(Spacer(1, 0.2 * inch))

    for task in tasks:
        story.append(Paragraph(f"<b>{task.title}</b> – {'Completed' if task.is_completed else 'In Progress'}", styles["Heading3"]))

        if task.deadline:
            story.append(Paragraph(f"Deadline: {task.deadline}", styles["BodyText"]))

        story.append(Paragraph(f"Description: {task.description}", styles["BodyText"]))
        
        assigned_names = ", ".join([a.user.user.get_full_name() for a in task.assigned_to.all()])
        story.append(Paragraph(f"Assigned To: {assigned_names or 'None'}", styles["BodyText"]))

        # Deliverables under each task
        story.append(Paragraph("<b>Deliverables:</b>", styles["BodyText"]))
        deliverables = task.deliverables.all()
        if deliverables:
            for d in deliverables:
                status = "Done" if d.is_done else "Pending"
                story.append(Paragraph(f"• {d.title} – {status}", styles["BodyText"]))
        else:
            story.append(Paragraph("No deliverables.", styles["BodyText"]))

        story.append(Spacer(1, 0.2 * inch))

    # Render PDF
    doc.build(story)
    return response