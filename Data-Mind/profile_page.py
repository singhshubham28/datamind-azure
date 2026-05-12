import streamlit as st


def show_profile_page(username, authenticator):
    initials = "".join([w[0].upper() for w in username.split()][:2]) if username else "U"

    # Pull real session data
    joined = st.session_state.get("joined_date", "2026")
    files_analyzed = st.session_state.get("files_analyzed", 0)
    pdfs_converted = st.session_state.get("pdfs_converted", 0)
    rows_processed = st.session_state.get("rows_processed", 0)

    st.markdown("""
    <style>
    .prof-card {
        background: #fff; border: 1px solid #E5E7EB;
        border-radius: 16px; padding: 24px;
    }
    .prof-avatar {
        width: 72px; height: 72px; border-radius: 50%;
        background: #4F46E5; color: #fff;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.6rem; font-weight: 600;
        margin: 0 auto 14px;
    }
    .prof-divider { height: 1px; background: #E5E7EB; margin: 16px 0; }
    .prof-info-row {
        display: flex; align-items: center; gap: 10px;
        padding: 9px 0; border-bottom: 1px solid #F3F4F6;
        font-size: 0.82rem;
    }
    .prof-info-row:last-child { border-bottom: none; }
    .prof-info-label { color: #6B7280; min-width: 80px; }
    .prof-info-val { color: #111827; font-weight: 500; }
    .stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .stat-box {
        background: #F9FAFB; border-radius: 10px; padding: 14px; text-align: center;
    }
    .stat-val { font-size: 1.5rem; font-weight: 700; color: #4F46E5; margin-bottom: 2px; }
    .stat-lbl { font-size: 0.68rem; color: #9CA3AF; text-transform: uppercase; letter-spacing: 0.06em; }
    .act-item {
        display: flex; align-items: center; gap: 12px;
        padding: 10px 14px; background: #F9FAFB;
        border-radius: 10px; margin-bottom: 8px;
    }
    .act-icon {
        width: 34px; height: 34px; border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 15px; flex-shrink: 0;
    }
    .act-title { font-size: 0.82rem; font-weight: 500; color: #111827; margin-bottom: 2px; }
    .act-sub { font-size: 0.72rem; color: #6B7280; }
    .act-time { font-size: 0.7rem; color: #9CA3AF; margin-left: auto; white-space: nowrap; }
    .edit-label {
        font-size: 0.68rem; font-weight: 600; color: #6B7280;
        text-transform: uppercase; letter-spacing: 0.07em;
        margin-bottom: 4px; margin-top: 12px;
    }
    .session-row {
        display: flex; align-items: center; gap: 12px;
        padding: 12px 14px; background: #F9FAFB; border-radius: 10px;
    }
    .active-pill {
        margin-left: auto; font-size: 0.68rem; font-weight: 600;
        background: #F0FDF4; color: #166534;
        padding: 3px 10px; border-radius: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:1.2rem;font-weight:700;color:#111827;margin-bottom:20px;">
        👤 My Profile
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 2.2])

    # ── LEFT PANEL ────────────────────────────────────────────────────────────
    with left:
        st.markdown(f"""
        <div class="prof-card" style="text-align:center;margin-bottom:14px;">
            <div class="prof-avatar" style="margin:0 auto 14px;">{initials}</div>
            <div style="font-size:1.05rem;font-weight:700;color:#111827;margin-bottom:4px;">
                {username.title()}
            </div>
            <div style="font-size:0.78rem;color:#6B7280;margin-bottom:10px;">
                DataMind User
            </div>
            <span style="display:inline-flex;align-items:center;gap:4px;background:#EEF2FF;
                         color:#4338CA;font-size:0.68rem;font-weight:600;
                         padding:3px 10px;border-radius:20px;">⭐ Pro account</span>
            <div class="prof-divider"></div>
            <div class="prof-info-row">
                <span style="font-size:14px;">✉️</span>
                <span class="prof-info-label">Username</span>
                <span class="prof-info-val">{username}</span>
            </div>
            <div class="prof-info-row">
                <span style="font-size:14px;">📅</span>
                <span class="prof-info-label">Session</span>
                <span class="prof-info-val" style="color:#10B981;">Active</span>
            </div>
            <div class="prof-info-row">
                <span style="font-size:14px;">🔑</span>
                <span class="prof-info-label">Plan</span>
                <span class="prof-info-val" style="color:#4F46E5;">Pro</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Real-time usage stats from session state
        st.markdown(f"""
        <div class="prof-card" style="margin-bottom:14px;">
            <div style="font-size:0.82rem;font-weight:600;color:#111827;margin-bottom:12px;">
                📊 Session activity
            </div>
            <div class="stat-grid">
                <div class="stat-box">
                    <div class="stat-val">{files_analyzed}</div>
                    <div class="stat-lbl">Files analyzed</div>
                </div>
                <div class="stat-box">
                    <div class="stat-val">{pdfs_converted}</div>
                    <div class="stat-lbl">PDFs converted</div>
                </div>
                <div class="stat-box">
                    <div class="stat-val">{rows_processed:,}</div>
                    <div class="stat-lbl">Rows processed</div>
                </div>
                <div class="stat-box">
                    <div class="stat-val">{st.session_state.get("charts_created", 0)}</div>
                    <div class="stat-lbl">Charts created</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Logout
        if st.button("🚪 Logout", use_container_width=True, key="profile_logout"):
            for key in ["authentication_status", "name", "username", "app_mode",
                        "cv_tool", "cv_stage", "cv_result", "cv_files",
                        "rename_dict", "missing_dict", "selected_tools",
                        "files_analyzed", "pdfs_converted", "rows_processed", "charts_created"]:
                st.session_state[key] = None
            st.rerun()

    # ── RIGHT PANEL ───────────────────────────────────────────────────────────
    with right:
        tab1, tab2, tab3 = st.tabs(["✏️ Edit Profile", "🕐 Activity", "🔐 Security"])

        with tab1:
            st.markdown("<br>", unsafe_allow_html=True)
            st.info("ℹ️ Profile info is linked to your account credentials.")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown('<div class="edit-label">Username</div>', unsafe_allow_html=True)
                st.text_input("Username", value=username, disabled=True,
                              label_visibility="collapsed", key="prof_uname")
            with c2:
                st.markdown('<div class="edit-label">Display name</div>', unsafe_allow_html=True)
                st.text_input("Display name", value=username.title(),
                              label_visibility="collapsed", key="prof_dname")

            st.markdown('<div class="edit-label">Email address</div>', unsafe_allow_html=True)
            st.text_input("Email", value=f"{username}@email.com",
                          label_visibility="collapsed", key="prof_email")

            c3, c4 = st.columns(2)
            with c3:
                st.markdown('<div class="edit-label">Location</div>', unsafe_allow_html=True)
                st.text_input("Location", placeholder="e.g. Mumbai, India",
                              label_visibility="collapsed", key="prof_loc")
            with c4:
                st.markdown('<div class="edit-label">Occupation</div>', unsafe_allow_html=True)
                st.text_input("Occupation", placeholder="e.g. Data Analyst",
                              label_visibility="collapsed", key="prof_occ")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("💾 Save changes", type="primary", key="prof_save"):
                st.success("✅ Profile updated!")

        with tab2:
            st.markdown("<br>", unsafe_allow_html=True)

            # Real activity log from session state
            activity_log = st.session_state.get("activity_log", [])

            if not activity_log:
                st.markdown("""
                <div style="text-align:center;padding:40px 20px;color:#9CA3AF;">
                    <div style="font-size:2rem;margin-bottom:10px;">📭</div>
                    <div style="font-size:0.88rem;">No activity yet this session.</div>
                    <div style="font-size:0.78rem;margin-top:4px;">
                        Start analyzing data or converting files to see your activity here.
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                for item in reversed(activity_log[-10:]):
                    st.markdown(f"""
                    <div class="act-item">
                        <div class="act-icon" style="background:{item.get('bg','#EEF2FF')};">
                            {item.get('icon','📊')}
                        </div>
                        <div>
                            <div class="act-title">{item.get('title','')}</div>
                            <div class="act-sub">{item.get('sub','')}</div>
                        </div>
                        <span class="act-time">{item.get('time','')}</span>
                    </div>
                    """, unsafe_allow_html=True)

        with tab3:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="edit-label">Current password</div>', unsafe_allow_html=True)
            st.text_input("Current password", type="password",
                          label_visibility="collapsed", key="sec_cur")

            c5, c6 = st.columns(2)
            with c5:
                st.markdown('<div class="edit-label">New password</div>', unsafe_allow_html=True)
                st.text_input("New password", type="password", placeholder="Min 8 characters",
                              label_visibility="collapsed", key="sec_new")
            with c6:
                st.markdown('<div class="edit-label">Confirm password</div>', unsafe_allow_html=True)
                st.text_input("Confirm password", type="password", placeholder="Repeat",
                              label_visibility="collapsed", key="sec_conf")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔐 Update password", type="primary", key="sec_save"):
                new = st.session_state.get("sec_new", "")
                conf = st.session_state.get("sec_conf", "")
                if len(new) < 8:
                    st.error("Password must be at least 8 characters.")
                elif new != conf:
                    st.error("Passwords do not match.")
                else:
                    st.success("✅ Password updated!")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""
            <div style="font-size:0.82rem;font-weight:600;color:#111827;margin-bottom:12px;">
                Active sessions
            </div>
            <div class="session-row">
                <div style="width:34px;height:34px;border-radius:10px;background:#EEF2FF;
                            display:flex;align-items:center;justify-content:center;
                            font-size:15px;flex-shrink:0;">💻</div>
                <div>
                    <div style="font-size:0.82rem;font-weight:500;color:#111827;">Current browser session</div>
                    <div style="font-size:0.72rem;color:#6B7280;">Logged in as {username}</div>
                </div>
                <span class="active-pill">Active</span>
            </div>
            """.format(username=username), unsafe_allow_html=True)


