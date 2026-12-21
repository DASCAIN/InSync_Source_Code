"""Standalone Client Analytics Dashboard for User Points, Voice Transcripts/Calls, and Chat Messages."""

import csv
import datetime

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import (
    ChatMessage,
    ChatSession,
    StudentTopicInteraction,
    UserPoints,
    UserProfile,
    VoiceCall,
)

IST_TZ = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def _format_ist(dt):
    if not dt:
        return "—"
    try:
        local_dt = dt.astimezone(IST_TZ)
        return f"{local_dt.day} {local_dt.strftime('%b %Y, %I:%M %p')} IST"
    except Exception:
        return str(dt)


def _profile_identifiers(profile):
    ids = {str(profile.pk)}
    if profile.email:
        ids.add(profile.email)
    if profile.user_id:
        ids.add(str(profile.user_id))
        if profile.user and profile.user.username:
            ids.add(profile.user.username)
    return ids


def _filtered_profiles(role_filter, search_q):
    qs = UserProfile.objects.select_related("role", "user").order_by("role__role_name", "name")
    if role_filter in ("student", "professor"):
        qs = qs.filter(role__role_code=role_filter)
    if search_q:
        qs = qs.filter(
            Q(name__icontains=search_q)
            | Q(email__icontains=search_q)
            | Q(user__username__icontains=search_q)
        )
    return qs


@staff_member_required(login_url="/admin/login/")
def client_dashboard_view(request, profile_id=None):
    role_filter = (request.GET.get("role") or "").strip().lower()
    if role_filter not in ("student", "professor"):
        role_filter = ""
    search_q = (request.GET.get("q") or "").strip()
    active_tab = (request.GET.get("tab") or "overview").strip().lower()
    if active_tab not in ("overview", "points", "voice", "chat"):
        active_tab = "overview"

    profiles = list(_filtered_profiles(role_filter, search_q))
    selected_profile = None
    if profile_id is not None:
        selected_profile = get_object_or_404(
            UserProfile.objects.select_related("role", "user"), pk=profile_id
        )

    # Scoped querysets (per selected user or filtered role/all)
    points_qs = UserPoints.objects.select_related("user", "user__role").order_by("-created_at")
    interactions_qs = StudentTopicInteraction.objects.select_related(
        "student", "student__role", "topic", "topic__subject"
    ).order_by("-started_at")
    calls_qs = VoiceCall.objects.all().order_by("-started_at")
    sessions_qs = (
        ChatSession.objects.select_related("user", "assignment", "question")
        .prefetch_related("messages")
        .order_by("-updated_at")
    )

    if selected_profile:
        points_qs = points_qs.filter(user=selected_profile)
        interactions_qs = interactions_qs.filter(student=selected_profile)
        idents = _profile_identifiers(selected_profile)
        calls_qs = calls_qs.filter(Q(user_id__in=idents) | Q(lead_id__in=idents))
        if selected_profile.user_id:
            sessions_qs = sessions_qs.filter(user_id=selected_profile.user_id)
        else:
            sessions_qs = sessions_qs.none()
    elif role_filter:
        points_qs = points_qs.filter(user__role__role_code=role_filter)
        interactions_qs = interactions_qs.filter(student__role__role_code=role_filter)
        role_user_ids = list(
            UserProfile.objects.filter(role__role_code=role_filter).values_list("user_id", flat=True)
        )
        sessions_qs = sessions_qs.filter(user_id__in=role_user_ids)

    if search_q and not selected_profile:
        points_qs = points_qs.filter(
            Q(user__name__icontains=search_q)
            | Q(user__email__icontains=search_q)
            | Q(reason__icontains=search_q)
            | Q(reference_id__icontains=search_q)
        )
        interactions_qs = interactions_qs.filter(
            Q(student__name__icontains=search_q)
            | Q(student__email__icontains=search_q)
            | Q(topic__name__icontains=search_q)
            | Q(transcript__icontains=search_q)
        )
        calls_qs = calls_qs.filter(
            Q(conversation_id__icontains=search_q)
            | Q(user_id__icontains=search_q)
            | Q(lead_id__icontains=search_q)
        )
        sessions_qs = sessions_qs.filter(
            Q(title__icontains=search_q)
            | Q(user__username__icontains=search_q)
            | Q(user__email__icontains=search_q)
            | Q(messages__content__icontains=search_q)
        ).distinct()

    total_points = points_qs.aggregate(total=Sum("points"))["total"] or 0
    total_voice_transcripts = interactions_qs.count()
    total_voice_calls = calls_qs.count()
    total_chat_sessions = sessions_qs.count()
    total_chat_messages = ChatMessage.objects.filter(session__in=sessions_qs).count()

    point_rows = list(points_qs[:200])
    interaction_rows = list(interactions_qs[:100])
    call_rows = list(calls_qs[:100])

    chat_threads = []
    for sess in sessions_qs[:60]:
        msgs = list(sess.messages.all().order_by("created_at"))
        chat_threads.append({
            "session": sess,
            "messages": msgs,
            "updated_label": _format_ist(sess.updated_at),
        })

    # Per-user quick summary metrics for directory
    users_count = UserProfile.objects.count()
    if role_filter:
        users_count = UserProfile.objects.filter(role__role_code=role_filter).count()

    export_query = []
    if selected_profile:
        export_query.append(f"user_id={selected_profile.pk}")
    if role_filter:
        export_query.append(f"role={role_filter}")
    export_qs_str = ("?" + "&".join(export_query)) if export_query else ""

    context = {
        "active_tab": active_tab,
        "role_filter": role_filter,
        "search_q": search_q,
        "profiles": profiles,
        "selected_profile": selected_profile,
        "users_count": users_count,
        "total_points": total_points,
        "total_voice_transcripts": total_voice_transcripts,
        "total_voice_calls": total_voice_calls,
        "total_chat_sessions": total_chat_sessions,
        "total_chat_messages": total_chat_messages,
        "point_rows": [
            {"obj": p, "created_label": _format_ist(p.created_at)} for p in point_rows
        ],
        "interaction_rows": [
            {
                "obj": v,
                "started_label": _format_ist(v.started_at),
                "ended_label": _format_ist(v.ended_at),
            }
            for v in interaction_rows
        ],
        "call_rows": [
            {
                "obj": c,
                "started_label": _format_ist(c.started_at),
                "ended_label": _format_ist(c.ended_at),
            }
            for c in call_rows
        ],
        "chat_threads": chat_threads,
        "export_qs_str": export_qs_str,
    }
    return render(request, "client_dashboard/dashboard.html", context)


@staff_member_required(login_url="/admin/login/")
def client_dashboard_export_csv(request, section):
    section = (section or "").strip().lower()
    if section not in ("points", "voice", "chat"):
        raise Http404("Unknown export section.")

    profile_id = (request.GET.get("user_id") or "").strip()
    role_filter = (request.GET.get("role") or "").strip().lower()
    selected_profile = None
    if profile_id.isdigit():
        selected_profile = UserProfile.objects.select_related("role", "user").filter(
            pk=int(profile_id)
        ).first()

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    suffix = f"_user_{selected_profile.pk}" if selected_profile else ""
    response["Content-Disposition"] = f'attachment; filename="insync_{section}{suffix}.csv"'
    writer = csv.writer(response)

    if section == "points":
        writer.writerow(["Date (IST)", "User", "Email", "Role", "Source", "Reason", "Reference ID", "Points"])
        qs = UserPoints.objects.select_related("user", "user__role").order_by("-created_at")
        if selected_profile:
            qs = qs.filter(user=selected_profile)
        elif role_filter in ("student", "professor"):
            qs = qs.filter(user__role__role_code=role_filter)
        for p in qs:
            writer.writerow([
                _format_ist(p.created_at),
                p.user.name,
                p.user.email,
                p.user.role.role_name if p.user.role else "",
                p.get_source_type_display(),
                p.reason,
                p.reference_id,
                p.points,
            ])
    elif section == "voice":
        writer.writerow(["Record Type", "User / ID", "Topic / Conversation ID", "Type / Status", "Started (IST)", "Ended (IST)", "Transcript"])
        iqs = StudentTopicInteraction.objects.select_related("student", "topic").order_by("-started_at")
        cqs = VoiceCall.objects.all().order_by("-started_at")
        if selected_profile:
            iqs = iqs.filter(student=selected_profile)
            idents = _profile_identifiers(selected_profile)
            cqs = cqs.filter(Q(user_id__in=idents) | Q(lead_id__in=idents))
        elif role_filter in ("student", "professor"):
            iqs = iqs.filter(student__role__role_code=role_filter)
        for v in iqs:
            writer.writerow([
                "Topic Transcript",
                f"{v.student.name} ({v.student.email})",
                v.topic.name,
                v.interaction_type,
                _format_ist(v.started_at),
                _format_ist(v.ended_at),
                v.transcript or "",
            ])
        for c in cqs:
            writer.writerow([
                "Voice Call",
                c.user_id or c.lead_id or "",
                c.conversation_id,
                c.status or "",
                _format_ist(c.started_at),
                _format_ist(c.ended_at),
                "",
            ])
    else:
        writer.writerow(["Session Title", "Username", "Email", "Role", "Timestamp (IST)", "Message"])
        sqs = ChatSession.objects.select_related("user").order_by("-updated_at")
        if selected_profile:
            sqs = sqs.filter(user_id=selected_profile.user_id) if selected_profile.user_id else sqs.none()
        elif role_filter in ("student", "professor"):
            role_uids = list(
                UserProfile.objects.filter(role__role_code=role_filter).values_list("user_id", flat=True)
            )
            sqs = sqs.filter(user_id__in=role_uids)
        msgs = ChatMessage.objects.filter(session__in=sqs).select_related("session", "session__user").order_by("session__updated_at", "created_at")
        for m in msgs:
            writer.writerow([
                m.session.title,
                m.session.user.username if m.session and m.session.user else "",
                m.session.user.email if m.session and m.session.user else "",
                m.role,
                _format_ist(m.created_at),
                m.content,
            ])

    return response
