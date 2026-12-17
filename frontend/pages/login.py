"""Login page for VisionPulse authentication."""

from __future__ import annotations

import streamlit as st
import html
from pathlib import Path

from frontend.api import call
from frontend.ui import components, layout


def render_login_page() -> bool:
    """Render the login page. Returns True if user is now authenticated."""
    st.set_page_config(page_title="VisionPulse - Login", page_icon=":material/login:", layout="centered")

    st.markdown(
        """
        <div style="
            max-width: 420px;
            margin: 80px auto;
            padding: 40px 32px;
            background: linear-gradient(145deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 16px;
            box-shadow: 0 25px 50px rgba(0,0,0,0.5);
            border: 1px solid #2a3a5e;
        ">
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f'''
        <div style="
            max-width: 420px;
            margin: 0 auto;
            padding: 50px 32px 32px;
            background: #0f0f23;
            border-radius: 16px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.4);
            border: 1px solid #263549;
        ">
            <div style="text-align: center; margin-bottom: 32px;">
                <div style="
                    width: 80px;
                    height: 80px;
                    background: linear-gradient(135deg, #e4b94f, #ffe398);
                    border-radius: 50%;
                    display: inline-flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0 auto 24px;
                    font-size: 32px;
                    color: #0d1625;
                    font-weight: bold;
                    box-shadow: 0 4px 12px rgba(228, 185, 79, 0.3);
                ">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                        <polygon points="12 2 15 22 27 8 2 8 12 2"/>
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                        <polyline points="22 4 12 14.01 9 11.01"/>
                    </svg>
                </div>
                <h1 style="color: #F5F5F5; font-size: 28px; font-weight: 600; margin-bottom: 4px;">
                    VisionPulse
                </h1>
                <p style="color: #a4b5cd; font-size: 14px;">Institute Management Dashboard</p>
            </div>

            <form style="display: flex; flex-direction: column; gap: 24px;">
                <div style="display: flex; flex-direction: column; gap: 8px;">
                    <label style="color: #a4b5cd; font-size: 13px; font-weight: 500;">
                        Email address
                    </label>
                    <input
                        type="email"
                        placeholder="you@institute.edu"
                        pattern="[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"
                        inputMode="email"
                        style="
                            width: 100%;
                            padding: 12px 16px;
                            background: #16213e;
                            border: 1px solid #2a3a5e;
                            border-radius: 8px;
                            color: #F5F5F5;
                            font-size: 14px;
                            font-family: inherit;
                            transition: border-color 0.2s, box-shadow 0.2s;
                        "
                        required
                        autocomplete="email"
                    >
                    <style>
                        input:focus {
                            outline: none;
                            border-color: #e4b94f;
                            box-shadow: 0 0 0 3px rgba(228, 185, 79, 0.15);
                        }
                    </style>
                </div>

                <div style="display: flex; flex-direction: column; gap: 8px;">
                    <label style="color: #a4b5cd; font-size: 13px; font-weight: 500;">
                        Password
                    </label>
                    <div style="position: relative;">
                        <input
                            type="password"
                            id="login-password"
                            placeholder="Enter your password"
                            style="
                                width: 100%;
                                padding: 12px 16px 12px 44px;
                                background: #16213e;
                                border: 1px solid #2a3a5e;
                                border-radius: 8px;
                                color: #F5F5F5;
                                font-size: 14px;
                                font-family: inherit;
                                transition: border-color 0.2s, box-shadow 0.2s;
                            "
                            required
                            autocomplete="current-password"
                        >
                        <span
                            style="
                                position: absolute;
                                left: 14px;
                                top: 50%;
                                transform: translateY(-50%);
                                color: #6a7a8c;
                                font-size: 14px;
                                pointer-events: none;
                            "
                        >
                            ••••••••••••••••
                        </span>
                        <button
                            type="button"
                            id="toggle-password"
                            style="
                                position: absolute;
                                right: 12px;
                                top: 50%;
                                transform: translateY(-50%);
                                background: none;
                                border: none;
                                color: #6a7a8c;
                                font-size: 14px;
                                padding: 4px;
                                cursor: pointer;
                                transition: color 0.2s;
                            "
                        >
                            :material/visibility-off:
                        </button>

                        <script>
                        // Password show/hide toggle
                        const pwdInput = document.getElementById('login-password');
                        const toggleBtn = document.getElementById('toggle-password');
                        
                        toggleBtn.addEventListener('click', function() {
                            const isPassword = pwdInput.type === 'password';
                            pwdInput.type = isPassword ? 'text' : 'password';
                            this.innerText = isPassword ? ':material/visibility:' : ':material/visibility-off:';
                        });
                        </script>
                    </div>
                </div>

                <div style="text-align: center;">
                    <button
                        type="submit"
                        style="
                            width: 100%;
                            padding: 12px 24px;
                            background: linear-gradient(135deg, #e4b94f, #ffe398);
                            border: none;
                            border-radius: 8px;
                            color: #0d1625;
                            font-size: 14px;
                            font-weight: 500;
                            font-family: inherit;
                            cursor: pointer;
                            margin-top: 8px;
                            transition: opacity 0.2s, transform 0.1s;
                            letter-spacing: 0.5px;
                        "
                        id="login-btn"
                    >
                        <span style="display: inline-block; transition: opacity 0.2s;">
                            Sign in
                        </span>
                    </button>
                </div>
            </form>

            <div style="margin-top: 24px; padding-top: 24px; border-top: 1px solid #263549; color: #6a7a8c; font-size: 12px;">
                <a href="#"
                   style="color: #6a7a8c; text-decoration: none;"
                   onclick="event.preventDefault(); window.open('/'); return false;">
                    Reset introduction (skip intro)
                </a>
            </div>

            <script>
            // Form submission
            const form = document.querySelector('form');
            const btn = document.getElementById('login-btn');
            
            form.addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const email = form.querySelector('input[type="email"]').value.trim();
                const password = document.getElementById('login-password').value;
                
                if (!email || !password) {
                    alert('Please enter both email and password');
                    return;
                }
                
                // Show loading state
                btn.disabled = true;
                btn.style.opacity = '0.7';
                
                try {
                    const response = await fetch('/auth.login', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-VisionPulse': '1',
                        },
                        body: JSON.stringify({ email, password })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        // Store user in session state and redirect
                        window.opener?.postMessage({ type: 'vp-login-success', email: data.email }, '*');
                        window.close();
                    } else {
                        alert(data.error || 'Login failed. Please try again.');
                        btn.disabled = false;
                        btn.style.opacity = '1';
                    }
                } catch (err) {
                    alert('Connection error. Is the backend running?');
                    btn.disabled = false;
                    btn.style.opacity = '1';
                }
            });
            
            // Auto-focus email input on load
            document.querySelector('input[type="email"]').focus();
            </script>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Handle login success from parent window (Streamlit embedding)
    login_success = st.session_state.get("vp_login_success")
    if login_success:
        email = login_success.get("email")
        st.session_state["vp_user"] = {
            "email": email,
            "authenticated": True,
        }
        st.session_state["vp_intro_complete"] = True  # Skip intro on next load
        # Clear the success flag
        st.session_state["vp_login_success"] = None
        st.rerun()

    return st.session_state.get("vp_user") is not None


def check_auth() -> bool:
    """Check if user is authenticated. Returns True if logged in."""
    return st.session_state.get("vp_user", {}).get("authenticated", False)


def logout():
    """Logout the current user."""
    # Notify backend to clear session
    try:
        call("auth.logout")
    except Exception:
        pass
    # Clear local session state
    if "vp_user" in st.session_state:
        del st.session_state["vp_user"]
    st.rerun()


def render_sidebar_with_auth() -> str:
    """Render sidebar, but hide navigation if not authenticated."""
    if not check_auth():
        # Show minimal login prompt in sidebar
        with st.sidebar:
            st.markdown(
                "<div style='padding: 40px 20px; text-align: center;'>"
                "<h2 style='color: #F5F5F5; margin-bottom: 16px;'>VisionPulse</h2>"
                "<p style='color: #6a7a8c; font-size: 14px; margin-bottom: 24px;'>"
                "Please log in to access the dashboard"
                "</p>"
                "</div>",
                unsafe_allow_html=True,
            )
            if st.button("Go to Login", type="primary", use_container_width=True):
                # This won't work well in embedded Streamlit, 
                # the login page replaces the whole app
                st.session_state["vp_force_login"] = True
                st.rerun()
        return "Login"
    
    # User is authenticated, render normal sidebar
    return layout.render_sidebar()


def check_page_access(page_name: str) -> bool:
    """Check if the current user can access a page. 
    Certain pages like Settings may require additional permissions.
    Currently all pages are accessible to authenticated users."""
    # All pages accessible to authenticated users
    # Future: add role-based access here
    return True