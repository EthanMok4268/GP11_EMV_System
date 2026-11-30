"""Application factory for the election management system."""
import os
import secrets
import time
from urllib.parse import urlparse

from flask import Flask, g, render_template, make_response, redirect, request, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect


# -------------------------------------------------------------------------
# APPLICATION CONFIGURATION & BLUEPRINT REGISTRATION
# -------------------------------------------------------------------------
TRANSLATIONS = {
    "en": {
        "page_title": "Election Management & Voting System",
        "brand": "E-Vote System",
        "user_label": "User:",
        "audit_log": "Audit Log",
        "logout": "Logout",
        "sign_in": "Sign In",
        "username": "Username",
        "password": "Password",
        "login": "Login",
        "forgot_password": "Forgot Password?",
        "register_link": "Register a new voter account",
        "forgot_title": "Forgot Password",
        "new_password": "New Password",
        "confirm_new_password": "Confirm New Password",
        "reset_password": "Reset Password",
        "back_to_sign_in": "Back to Sign In",
        "reg_title": "Voter Registration",
        "reg_password_help": "Use at least {min_len} characters, including an English letter and a digit.",
        "reg_submit": "Register Voter Account",
        "reg_back_login": "Back to Login",
        "dash_title": "Elections",
        "dash_create_new": "Create New Election",
        "dash_closed_early": "(closed early, scheduled end: {end_time})",
        "dash_eligibility": "Eligibility: {status}",
        "dash_voted": "Voted ✔",
        "dash_open_election": "Open Election",
        "dash_empty_admin_title": "No elections yet",
        "dash_empty_admin_desc": "Create your first election to get started.",
        "dash_create_first": "Create First Election",
        "dash_empty_voter_title": "No elections available",
        "dash_empty_voter_desc": "Please check back later for available elections.",
        "create_candidate_label": "Candidate",
        "create_remove": "Remove",
        "create_candidate_name": "Candidate Name",
        "create_manifesto": "Manifesto / Bio",
        "create_candidate_photo": "Candidate Photo",
        "create_photo_optional_hint": "(optional, PNG/JPG/WEBP)",
        "create_back_to_elections": "Back to Elections",
        "create_title": "Create New Election",
        "create_subtitle": "Set up the election and its candidates in one place. You can keep preparing it after saving.",
        "create_draft_strong": "Saved as a draft.",
        "create_draft_desc": "At least two candidates with complete manifestos are required before you can confirm the election and open voting.",
        "create_details_title": "Election Details",
        "create_details_desc": "Tell voters what this election is about.",
        "create_field_title": "Title",
        "create_required": "(required)",
        "create_field_description": "Description",
        "create_optional": "(optional)",
        "create_start_time": "Start Time",
        "create_end_time": "End Time",
        "create_schedule_help": "The end time must be after the start time.",
        "create_candidates_title": "Candidates",
        "create_optional_for_drafts": "Optional for drafts",
        "create_candidate_help": "Add candidates now or later. Each candidate needs a name and manifesto. Completely blank entries are skipped.",
        "create_no_candidates": "No candidates added. You can still save this election as a draft.",
        "create_add_candidate": "+ Add Candidate",
        "create_noscript_help": "You can enter a candidate here and add more from the election detail page after saving.",
        "create_empty_confirm_title": "Create without candidates?",
        "create_empty_confirm_desc": "This election has no candidates. Create it as a draft anyway? You can add candidates later.",
        "create_cancel": "Cancel",
        "create_confirm_creation": "Confirm Creation",
        "create_submit": "Create Election",
        "create_close": "Close",
        "detail_back_to_elections": "Back to Elections",
        "detail_confirm_end_early": "Are you sure you want to end this election early and publish results?",
        "detail_end_early": "End Election Early",
        "detail_delete_election": "Delete Election",
        "detail_delete_noscript": "JavaScript is required to confirm election deletion.",
        "detail_start": "Start",
        "detail_end": "End",
        "detail_closed_early": "(closed early, scheduled end: {end_time})",
        "detail_close": "Close",
        "detail_delete_confirm_prompt": "Delete {title}?",
        "detail_delete_warning": "All election settings, candidates, ballots, results, and participation records will be permanently deleted. This cannot be undone.",
        "detail_delete_audit": "Administrative audit logs will be retained, and this deletion will be recorded.",
        "detail_cancel": "Cancel",
        "detail_confirm_deletion": "Confirm Deletion",
        "detail_published_results": "Official Published Results (Total Votes: {total_votes})",
        "detail_votes_count": "{votes} votes ({pct}%)",
        "detail_candidates_ballot": "Candidates & Ballot",
        "detail_eligibility_status": "Your Eligibility Status",
        "detail_need_eligibility": "You must request eligibility approval before voting in this election.",
        "detail_request_participation": "Request Participation",
        "detail_remove": "Remove",
        "detail_edit": "Edit",
        "detail_candidate_name": "Candidate Name",
        "detail_manifesto": "Manifesto / Bio",
        "detail_candidate_photo_optional": "Candidate Photo (Optional, PNG/JPG/WEBP)",
        "detail_save_candidate": "Save Candidate",
        "detail_no_candidates": "No candidates registered yet.",
        "detail_already_voted": "You have already cast your ballot in this election.",
        "detail_submit_ballot": "Confirm & Submit Anonymous Ballot",
        "detail_readiness": "Election Readiness",
        "detail_candidates_count": "Candidates",
        "detail_at_least_two": "(at least 2 required)",
        "detail_draft_help": "This draft is visible only to administrators. Prepare the complete roster, then confirm the election to start voting or keep its scheduled start.",
        "detail_confirm_election": "Confirm Election",
        "detail_confirmed_help": "The roster is confirmed. Voting will begin at the scheduled time. Changing candidates returns this election to draft and requires confirmation again.",
        "detail_edit_election": "Edit Election",
        "detail_edit_help_active": "Voting has started. The start time is locked, and the end time can only stay the same or be extended.",
        "detail_edit_help_upcoming": "The start time must remain in the future.",
        "detail_edit_help_draft": "Prepare this draft and update its schedule before confirming. An expired draft can be rescheduled.",
        "detail_field_title": "Title",
        "detail_field_description": "Description",
        "detail_start_time": "Start Time",
        "detail_end_time": "End Time",
        "detail_save_changes": "Save Changes",
        "detail_closed_locked": "This election is closed. Election settings are locked.",
        "detail_add_candidate": "Add Candidate",
        "detail_photo_optional": "Photo (Optional, PNG/JPG/WEBP)",
        "detail_voter_eligibility": "Voter Eligibility Management",
        "detail_eligibility_closed": "This election is closed. Voter eligibility can no longer be changed.",
        "detail_voted_badge": "Voted",
        "detail_approve": "Approve",
        "detail_reject": "Reject",
        "detail_no_requests": "No participation requests yet.",
        "audit_back_to_elections": "Back to Elections",
        "audit_title": "Administrative Audit Log",
        "audit_entries_aria": "Administrative audit entries",
        "audit_empty": "No admin actions recorded yet.",
        "audit_load_more": "Load More",
        "csrf_title": "Form verification failed",
        "csrf_heading": "Form verification failed",
        "csrf_message": "Return to the previous page, refresh it, and submit the form again.",
        "csrf_go_dashboard": "Go to the dashboard",
    },
    "zh-Hant": {
        "page_title": "選舉管理及電子投票系統",
        "brand": "電子投票系統",
        "user_label": "使用者：",
        "audit_log": "審計日誌",
        "logout": "登出",
        "sign_in": "登入",
        "username": "使用者名稱",
        "password": "密碼",
        "login": "登入",
        "forgot_password": "忘記密碼？",
        "register_link": "註冊新選民帳號",
        "forgot_title": "重設密碼",
        "new_password": "新密碼",
        "confirm_new_password": "確認新密碼",
        "reset_password": "重設密碼",
        "back_to_sign_in": "返回登入頁面",
        "reg_title": "選民註冊",
        "reg_password_help": "請使用至少 {min_len} 個字元，並包含英文字母與數字。",
        "reg_submit": "註冊選民帳號",
        "reg_back_login": "返回登入",
        "dash_title": "選舉列表",
        "dash_create_new": "建立新選舉",
        "dash_closed_early": "（已提前結束，原定結束時間：{end_time}）",
        "dash_eligibility": "投票資格：{status}",
        "dash_voted": "已投票 ✔",
        "dash_open_election": "進入選舉",
        "dash_empty_admin_title": "目前尚無選舉",
        "dash_empty_admin_desc": "建立第一場選舉以開始使用。",
        "dash_create_first": "建立第一場選舉",
        "dash_empty_voter_title": "目前沒有可參與的選舉",
        "dash_empty_voter_desc": "請稍後再回來查看是否有開放的選舉。",
        "create_candidate_label": "候選人",
        "create_remove": "移除",
        "create_candidate_name": "候選人姓名",
        "create_manifesto": "政綱／簡介",
        "create_candidate_photo": "候選人照片",
        "create_photo_optional_hint": "（選填，PNG／JPG／WEBP）",
        "create_back_to_elections": "返回選舉列表",
        "create_title": "建立新選舉",
        "create_subtitle": "在同一個頁面設定選舉與候選人資料，儲存後仍可繼續準備。",
        "create_draft_strong": "將儲存為草稿。",
        "create_draft_desc": "確認選舉並開放投票前，至少需要兩位具備完整政綱的候選人。",
        "create_details_title": "選舉詳情",
        "create_details_desc": "向選民說明這場選舉的內容。",
        "create_field_title": "標題",
        "create_required": "（必填）",
        "create_field_description": "說明",
        "create_optional": "（選填）",
        "create_start_time": "開始時間",
        "create_end_time": "結束時間",
        "create_schedule_help": "結束時間必須晚於開始時間。",
        "create_candidates_title": "候選人",
        "create_optional_for_drafts": "草稿階段為選填",
        "create_candidate_help": "可立即或稍後新增候選人。每位候選人都需要姓名與政綱，完全空白的欄位會被略過。",
        "create_no_candidates": "尚未新增候選人，你仍可先將此選舉儲存為草稿。",
        "create_add_candidate": "+ 新增候選人",
        "create_noscript_help": "你可先在此輸入一位候選人，儲存後再前往選舉詳情頁新增更多候選人。",
        "create_empty_confirm_title": "要在沒有候選人的情況下建立嗎？",
        "create_empty_confirm_desc": "這場選舉目前沒有候選人，仍要先建立為草稿嗎？之後可再補加候選人。",
        "create_cancel": "取消",
        "create_confirm_creation": "確認建立",
        "create_submit": "建立選舉",
        "create_close": "關閉",
        "detail_back_to_elections": "返回選舉列表",
        "detail_confirm_end_early": "確定要提前結束這場選舉並公布結果嗎？",
        "detail_end_early": "提前結束選舉",
        "detail_delete_election": "刪除選舉",
        "detail_delete_noscript": "需要啟用 JavaScript 才能確認刪除選舉。",
        "detail_start": "開始時間",
        "detail_end": "結束時間",
        "detail_closed_early": "（已提前結束，原定結束時間：{end_time}）",
        "detail_close": "關閉",
        "detail_delete_confirm_prompt": "確定要刪除「{title}」嗎？",
        "detail_delete_warning": "所有選舉設定、候選人、選票、結果與參與紀錄都將被永久刪除，且無法復原。",
        "detail_delete_audit": "管理員審計日誌將會保留，並記錄此次刪除操作。",
        "detail_cancel": "取消",
        "detail_confirm_deletion": "確認刪除",
        "detail_published_results": "正式公布結果（總票數：{total_votes}）",
        "detail_votes_count": "{votes} 票（{pct}%）",
        "detail_candidates_ballot": "候選人與選票",
        "detail_eligibility_status": "你的投票資格狀態",
        "detail_need_eligibility": "參與此選舉投票前，必須先申請投票資格核准。",
        "detail_request_participation": "申請參與投票",
        "detail_remove": "移除",
        "detail_edit": "編輯",
        "detail_candidate_name": "候選人姓名",
        "detail_manifesto": "政綱／簡介",
        "detail_candidate_photo_optional": "候選人照片（選填，PNG／JPG／WEBP）",
        "detail_save_candidate": "儲存候選人",
        "detail_no_candidates": "尚未登記任何候選人。",
        "detail_already_voted": "你已在此選舉中投下選票。",
        "detail_submit_ballot": "確認並提交匿名選票",
        "detail_readiness": "選舉就緒狀態",
        "detail_candidates_count": "候選人數",
        "detail_at_least_two": "（至少需要 2 位）",
        "detail_draft_help": "此草稿僅管理員可見。請備妥完整候選人名單後確認選舉，以依排程開始或維持排程開始時間。",
        "detail_confirm_election": "確認選舉",
        "detail_confirmed_help": "候選人名單已確認，投票將於排程時間開始；若變更候選人，選舉將退回草稿狀態並需重新確認。",
        "detail_edit_election": "編輯選舉",
        "detail_edit_help_active": "投票已開始，開始時間已鎖定，結束時間僅可維持不變或延後。",
        "detail_edit_help_upcoming": "開始時間必須設定在未來。",
        "detail_edit_help_draft": "確認前可先準備草稿並更新時間排程；已逾期的草稿可重新安排時間。",
        "detail_field_title": "標題",
        "detail_field_description": "說明",
        "detail_start_time": "開始時間",
        "detail_end_time": "結束時間",
        "detail_save_changes": "儲存變更",
        "detail_closed_locked": "此選舉已結束，選舉設定已鎖定。",
        "detail_add_candidate": "新增候選人",
        "detail_photo_optional": "照片（選填，PNG／JPG／WEBP）",
        "detail_voter_eligibility": "選民資格管理",
        "detail_eligibility_closed": "此選舉已結束，無法再變更選民資格。",
        "detail_voted_badge": "已投票",
        "detail_approve": "核准",
        "detail_reject": "拒絕",
        "detail_no_requests": "目前尚無參與申請。",
        "audit_back_to_elections": "返回選舉列表",
        "audit_title": "管理員審計日誌",
        "audit_entries_aria": "管理員審計紀錄",
        "audit_empty": "目前尚無管理員操作紀錄。",
        "audit_load_more": "載入更多",
        "csrf_title": "表單驗證失敗",
        "csrf_heading": "表單驗證失敗",
        "csrf_message": "請返回上一頁並重新整理後，再重新提交表單。",
        "csrf_go_dashboard": "前往總覽頁面",
    },
}
def create_app(test_config=None):
    os.environ.setdefault("TZ", "Asia/Hong_Kong")
    if hasattr(time, "tzset"):
        time.tzset()

    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=True,
        DATABASE=os.environ.get("DATABASE") or "election_system.db",
    )
    if test_config is not None:
        app.config.update(test_config)
        if app.testing and "SECRET_KEY" not in test_config:
            app.config["SECRET_KEY"] = secrets.token_urlsafe(32)

    secret_key = app.config["SECRET_KEY"]
    if (
        not isinstance(secret_key, str)
        or len(secret_key.strip()) < 32
        or secret_key.strip() == "dev-secret-key-change-in-production"
    ):
        raise RuntimeError("Set SECRET_KEY to a randomly generated value of at least 32 characters.")

    CSRFProtect(app)

    @app.route("/set-language/<lang>")
    def set_language(lang):
        selected = lang if lang in ("en", "zh-Hant") else "en"
        target = url_for("elections.dashboard")
        if request.referrer:
            parsed = urlparse(request.referrer)
            if not parsed.netloc or parsed.netloc == request.host:
                target = parsed.path or target
                if parsed.query:
                    target = f"{target}?{parsed.query}"
        resp = make_response(redirect(target))
        resp.set_cookie("lang", selected, max_age=60 * 60 * 24 * 365, samesite="Lax")
        return resp

    @app.context_processor
    def inject_translations():
        lang = request.cookies.get("lang", "en")
        if lang not in TRANSLATIONS:
            lang = "en"

        def t(key, **kwargs):
            template_str = TRANSLATIONS[lang].get(key, TRANSLATIONS["en"].get(key, key))
            return template_str.format(**kwargs) if kwargs else template_str

        return {"t": t, "current_lang": lang}


    @app.errorhandler(CSRFError)
    def handle_csrf_error(_error):
        return render_template("csrf_error.html"), 400, {"Cache-Control": "no-store"}

    @app.after_request
    def prevent_csrf_token_caching(response):
        if app.config["WTF_CSRF_FIELD_NAME"] in g:
            response.cache_control.no_store = True
        return response

    from . import db
    db.init_app(app)

    from . import admin, auth, elections, voting
    app.register_blueprint(auth.bp)
    app.register_blueprint(elections.bp)
    app.register_blueprint(voting.bp)
    app.register_blueprint(admin.bp)
    return app
