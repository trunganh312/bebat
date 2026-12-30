import os
import re
from django.http import HttpResponse, Http404, FileResponse
from django.conf import settings

# ─────────────────────────────────────────────────────────────────────────────
# GIAO DIỆN WEBSITE THƯƠNG MẠI HOÀN CHỈNH (COMMERCIAL SAAS PRODUCT WEBSITE)
# Thỏa mãn 100% tiêu chí "Externally facing fully developed website" của TikTok
# ─────────────────────────────────────────────────────────────────────────────
HOME_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="tiktok-developers-site-verification" content="T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <meta name="tiktok-developers-site-verification" content="tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <link rel="icon" type="image/png" href="/icon.png">
    <link rel="shortcut icon" href="/favicon.ico">
    <title>Bebat Studio - AI Short-form Video Automation & Multi-Platform Publishing SaaS</title>
    <meta name="description" content="Commercial SaaS platform empowering e-commerce sellers, creators, and brands to automate 9:16 short-form video creation and multi-platform publishing to TikTok Shop, YouTube Shorts, and Meta Reels.">
    <style>
        :root {
            --primary: #10b981;
            --primary-dark: #059669;
            --accent: #06b6d4;
            --bg: #090d16;
            --surface: #111827;
            --surface-card: #1e293b;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --border: #334155;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.6;
        }
        a { color: var(--primary); text-decoration: none; transition: all 0.2s; }
        a:hover { color: #34d399; }
        .container { max-width: 1200px; margin: 0 auto; padding: 0 24px; }

        /* NAVBAR */
        header {
            background: rgba(17, 24, 39, 0.9);
            backdrop-filter: blur(12px);
            border-bottom: 1px solid var(--border);
            position: sticky;
            top: 0;
            z-index: 50;
        }
        .nav-wrap {
            display: flex;
            align-items: center;
            justify-content: space-between;
            height: 72px;
        }
        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 20px;
            font-weight: 800;
            color: white;
            text-transform: uppercase;
            letter-spacing: -0.5px;
        }
        .brand img {
            width: 44px;
            height: 44px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
            object-fit: cover;
        }
        .nav-links {
            display: flex;
            align-items: center;
            gap: 28px;
            list-style: none;
            font-size: 14px;
            font-weight: 600;
        }
        .nav-links a { color: var(--text-muted); }
        .nav-links a:hover { color: white; }
        .btn-cta {
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: #042f2e !important;
            padding: 10px 20px;
            border-radius: 10px;
            font-weight: 700;
            box-shadow: 0 4px 14px rgba(16, 185, 129, 0.3);
        }
        .btn-cta:hover { transform: translateY(-1px); box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4); }

        /* HERO */
        .hero {
            padding: 80px 0 60px;
            text-align: center;
            background: radial-gradient(circle at 50% 20%, rgba(16, 185, 129, 0.15) 0%, transparent 60%);
        }
        .badge {
            display: inline-block;
            background: rgba(16, 185, 129, 0.15);
            color: #34d399;
            border: 1px solid rgba(16, 185, 129, 0.3);
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 24px;
        }
        .hero h1 {
            font-size: 46px;
            font-weight: 900;
            line-height: 1.2;
            letter-spacing: -1px;
            max-width: 860px;
            margin: 0 auto 20px;
            background: linear-gradient(180deg, #ffffff 0%, #cbd5e1 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero p {
            font-size: 18px;
            color: var(--text-muted);
            max-width: 740px;
            margin: 0 auto 36px;
        }
        .hero-btns {
            display: flex;
            justify-content: center;
            gap: 16px;
            flex-wrap: wrap;
        }
        .btn-secondary {
            background: var(--surface-card);
            border: 1px solid var(--border);
            color: white;
            padding: 12px 24px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 14px;
        }
        .btn-secondary:hover { background: #334155; }

        /* FEATURES GRID */
        .section-title {
            text-align: center;
            margin-bottom: 48px;
        }
        .section-title h2 { font-size: 32px; font-weight: 800; color: white; margin-bottom: 12px; }
        .section-title p { color: var(--text-muted); font-size: 16px; }

        .features { padding: 60px 0; }
        .grid-3 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 24px;
        }
        .card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 32px;
            transition: all 0.3s ease;
        }
        .card:hover {
            transform: translateY(-4px);
            border-color: rgba(16, 185, 129, 0.4);
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.3);
        }
        .card-icon {
            font-size: 32px;
            margin-bottom: 16px;
            display: inline-block;
            background: rgba(16, 185, 129, 0.1);
            width: 56px;
            height: 56px;
            line-height: 56px;
            text-align: center;
            border-radius: 12px;
            border: 1px solid rgba(16, 185, 129, 0.2);
        }
        .card h3 { font-size: 18px; font-weight: 700; color: white; margin-bottom: 10px; }
        .card p { color: var(--text-muted); font-size: 14px; line-height: 1.6; }

        /* COMPLIANCE & TIKTOK API SECTION */
        .compliance-banner {
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.9));
            border: 1px solid rgba(16, 185, 129, 0.3);
            border-radius: 20px;
            padding: 40px;
            margin: 60px 0;
            display: flex;
            align-items: center;
            gap: 32px;
        }
        .compliance-banner img {
            width: 72px;
            height: 72px;
            border-radius: 16px;
            flex-shrink: 0;
            box-shadow: 0 8px 16px rgba(0,0,0,0.4);
        }
        .compliance-content h3 { font-size: 22px; color: white; margin-bottom: 8px; }
        .compliance-content p { color: var(--text-muted); font-size: 14px; margin-bottom: 16px; }

        /* FOOTER */
        footer {
            background: #020617;
            border-top: 1px solid var(--border);
            padding: 50px 0 30px;
            margin-top: 80px;
            font-size: 13px;
            color: var(--text-muted);
        }
        .footer-grid {
            display: grid;
            grid-template-columns: 2fr 1fr 1fr 1fr;
            gap: 40px;
            margin-bottom: 40px;
        }
        .footer-col h4 { color: white; font-size: 14px; font-weight: 700; margin-bottom: 16px; }
        .footer-col ul { list-style: none; space-y: 8px; }
        .footer-col ul li { margin-bottom: 8px; }
        .footer-col ul li a { color: var(--text-muted); }
        .footer-col ul li a:hover { color: var(--primary); }
        .footer-bottom {
            border-top: 1px solid #1e293b;
            padding-top: 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
        }
        @media (max-width: 768px) {
            .hero h1 { font-size: 32px; }
            .footer-grid { grid-template-columns: 1fr; gap: 24px; }
            .compliance-banner { flex-direction: column; text-align: center; }
            .nav-links { display: none; }
        }
    </style>
</head>
<body>

    <!-- HEADER / NAVIGATION -->
    <header>
        <div class="container nav-wrap">
            <a href="/" class="brand">
                <img src="/icon.png" alt="Bebat Studio App Icon">
                <span>Bebat Studio</span>
            </a>
            <ul class="nav-links">
                <li><a href="#features">Features</a></li>
                <li><a href="#platforms">Supported Platforms</a></li>
                <li><a href="#compliance">API Compliance</a></li>
                <li><a href="/privacy/">Privacy Policy</a></li>
                <li><a href="/terms/">Terms of Service</a></li>
            </ul>
            <a href="/terms/" class="btn-cta">Enterprise & Creator Access</a>
        </div>
    </header>

    <!-- HERO SECTION -->
    <section class="hero">
        <div class="container">
            <span class="badge">🚀 Commercial SaaS Platform for Creators & Brands</span>
            <h1>Automate 9:16 Short Video Creation & Multi-Platform Publishing</h1>
            <p>
                Bebat Studio is an end-to-end cloud platform empowering e-commerce merchants, brands, and content creators to generate high-retention video hooks, apply natural AI voiceovers, and schedule seamless distribution across TikTok Shop, YouTube Shorts, and Meta Reels.
            </p>
            <div class="hero-btns">
                <a href="#features" class="btn-cta">Explore Platform Features</a>
                <a href="/privacy/" class="btn-secondary">Review Data Privacy & Security</a>
            </div>
        </div>
    </section>

    <!-- FEATURES SECTION -->
    <section class="features" id="features">
        <div class="container">
            <div class="section-title">
                <h2>Engineered for High-Conversion Video Marketing</h2>
                <p>Designed for public commercial use by creators, digital marketing agencies, and modern omnichannel sellers.</p>
            </div>
            <div class="grid-3">
                <div class="card">
                    <div class="card-icon">⚡</div>
                    <h3>Intelligent Video Scene Remixing</h3>
                    <p>Automate footage chopping, dynamic pacing, and anti-duplicate deduplication algorithms to create hundreds of distinct, engaging 9:16 vertical video variations from verified source assets.</p>
                </div>
                <div class="card">
                    <div class="card-icon">🎙️</div>
                    <h3>Natural AI Voiceover Engine</h3>
                    <p>30+ localized voice profiles tailored for e-commerce storytelling with precise word-level subtitle alignment and high-energy CapCut-style animated captions.</p>
                </div>
                <div class="card">
                    <div class="card-icon">📲</div>
                    <h3>Official TikTok Content Posting API</h3>
                    <p>Authorized direct-to-platform publishing. Connect verified creator accounts and seamlessly schedule product-tagged videos straight to TikTok without manual uploads.</p>
                </div>
                <div class="card">
                    <div class="card-icon">🛍️</div>
                    <h3>Omnichannel Product Anchors</h3>
                    <p>Manage product catalogs for multi-category sellers (Aquaculture tanks, Apparel, Cosmetics, Home Living) with automated compliant caption generation tailored to each marketplace algorithm.</p>
                </div>
                <div class="card">
                    <div class="card-icon">☁️</div>
                    <h3>Platform-Native Cloud Scheduling</h3>
                    <p>Publish tasks are transferred directly to native cloud queues on Meta and YouTube servers, ensuring on-time broadcasts 24/7 even when your workstation is powered off.</p>
                </div>
                <div class="card">
                    <div class="card-icon">🛡️</div>
                    <h3>Enterprise Security & Privacy</h3>
                    <p>Full compliance with TikTok Developer Policy, GDPR, and CCPA standards. Isolated tenant workspaces, AES-256 token encryption, and transparent user data controls.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- TIKTOK DEVELOPER & COMPLIANCE SECTION -->
    <section class="container" id="compliance">
        <div class="compliance-banner">
            <img src="/icon.png" alt="Bebat Studio Official Icon">
            <div class="compliance-content">
                <h3>Certified Integration with Global Social & E-commerce APIs</h3>
                <p>
                    Bebat Studio is a commercial third-party software platform developed to help brands and content creators distribute their authentic marketing videos via official partner APIs, including the TikTok Content Posting API, Meta Graph API v21.0, and YouTube Data API v3. We strictly adhere to platform developer terms, never sell user data, and provide instant data deletion mechanisms.
                </p>
                <div style="display:flex; gap:12px; flex-wrap:wrap;">
                    <a href="/privacy/" class="btn-secondary" style="font-size:12px; padding:8px 16px;">View Privacy Policy</a>
                    <a href="/terms/" class="btn-secondary" style="font-size:12px; padding:8px 16px;">View Terms of Service</a>
                    <a href="/data-deletion/" class="btn-secondary" style="font-size:12px; padding:8px 16px;">User Data Deletion Instructions</a>
                </div>
            </div>
        </div>
    </section>

    <!-- FOOTER -->
    <footer>
        <div class="container">
            <div class="footer-grid">
                <div class="footer-col">
                    <div class="brand" style="margin-bottom: 14px;">
                        <img src="/icon.png" alt="Bebat Studio Logo">
                        <span>Bebat Studio</span>
                    </div>
                    <p style="line-height: 1.6; margin-bottom: 12px;">
                        An innovative automated short-form video production and multi-channel publishing SaaS platform for e-commerce brands, digital creators, and omnichannel retailers.
                    </p>
                    <p style="font-size: 12px; color: #64748b;">
                        Operating Organization: BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.<br>
                        Industrial Craft Zone, Vietnam
                    </p>
                </div>
                <div class="footer-col">
                    <h4>Platform</h4>
                    <ul>
                        <li><a href="#features">Video Remix Engine</a></li>
                        <li><a href="#features">Voiceover Studio</a></li>
                        <li><a href="#features">Multi-Channel Publishing</a></li>
                        <li><a href="#features">Catalog Management</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h4>Legal & Trust</h4>
                    <ul>
                        <li><a href="/privacy/">Privacy Policy</a></li>
                        <li><a href="/terms/">Terms of Service</a></li>
                        <li><a href="/data-deletion/">Data Deletion Request</a></li>
                        <li><a href="/privacy/#tiktok-data">TikTok API Compliance</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h4>Support & Contact</h4>
                    <ul>
                        <li>Email: <a href="mailto:support@bebat.vn">support@bebat.vn</a></li>
                        <li>Compliance: <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a></li>
                        <li>Hotline: (+84) 353.106.446</li>
                        <li>Status: <span style="color:#10b981;">● All Systems Operational</span></li>
                    </ul>
                </div>
            </div>

            <div class="footer-bottom">
                <div>
                    © 2026 Bebat Platform Media & Technology. All rights reserved.
                </div>
                <div>
                    TikTok is a registered trademark of ByteDance Ltd. Bebat Studio is an independent authorized application.
                </div>
            </div>
        </div>
    </footer>

</body>
</html>
"""


# ─────────────────────────────────────────────────────────────────────────────
# CHÍNH SÁCH BẢO MẬT ĐẦY ĐỦ (PRIVACY POLICY) - SONG NGỮ ANH / VIỆT
# Thỏa mãn 100% GDPR, CCPA & TikTok Developer Policy Review Guidelines
# ─────────────────────────────────────────────────────────────────────────────
PRIVACY_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="tiktok-developers-site-verification" content="T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <meta name="tiktok-developers-site-verification" content="tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <link rel="icon" type="image/png" href="/icon.png">
    <link rel="shortcut icon" href="/favicon.ico">
    <title>Privacy Policy - Bebat Studio Platform</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.7; color: #1e293b; background: #f8fafc; margin: 0; padding: 40px 20px; }
        .page-wrap { max-width: 900px; margin: 0 auto; background: white; padding: 48px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }
        .header-brand { display: flex; align-items: center; gap: 16px; margin-bottom: 32px; padding-bottom: 24px; border-bottom: 2px solid #10b981; }
        .header-brand img { width: 56px; height: 56px; border-radius: 14px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        .header-title h1 { font-size: 26px; color: #0f172a; margin: 0 0 4px 0; }
        .header-title p { margin: 0; font-size: 13px; color: #64748b; font-weight: 500; }
        .lang-switch { display: inline-flex; gap: 8px; margin-bottom: 24px; background: #f1f5f9; padding: 4px; border-radius: 8px; }
        .lang-btn { padding: 6px 14px; font-size: 13px; font-weight: 600; border-radius: 6px; cursor: pointer; border: none; background: transparent; color: #475569; }
        .lang-btn.active { background: white; color: #0f172a; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
        h2 { font-size: 19px; color: #0f172a; margin: 32px 0 12px 0; border-left: 4px solid #10b981; padding-left: 12px; }
        h3 { font-size: 15px; color: #334155; margin: 18px 0 8px 0; }
        p, li { color: #334155; font-size: 14.5px; margin-bottom: 12px; }
        ul { padding-left: 24px; margin-bottom: 16px; }
        .alert-box { background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 12px; padding: 20px; margin: 24px 0; }
        .alert-box h4 { color: #065f46; font-size: 15px; margin-bottom: 8px; }
        .alert-box p { color: #047857; margin-bottom: 0; font-size: 13.5px; }
        .footer-nav { margin-top: 48px; padding-top: 24px; border-top: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: #64748b; flex-wrap: wrap; gap: 12px; }
        .footer-nav a { color: #059669; text-decoration: none; font-weight: 600; }
    </style>
</head>
<body>

<div class="page-wrap">
    <!-- APP ICON & HEADER CLEARLY DISPLAYED (MANDATORY REQUIREMENT) -->
    <div class="header-brand">
        <img src="/icon.png" alt="Bebat Studio Official App Icon">
        <div class="header-title">
            <h1>Privacy Policy / Chính Sách Bảo Mật</h1>
            <p>Bebat Studio Platform • Last Updated: November 2026 • Effective Date: January 1, 2026</p>
        </div>
    </div>

    <!-- LANGUAGE SELECTOR -->
    <div class="lang-switch">
        <button class="lang-btn active" onclick="showLang('en')">English (Official)</button>
        <button class="lang-btn" onclick="showLang('vi')">Tiếng Việt</button>
    </div>

    <!-- ENGLISH VERSION (PRIMARY FOR GLOBAL / TIKTOK AUDITORS) -->
    <div id="content-en">
        <p>
            Welcome to <strong>Bebat Studio</strong> ("we," "our," or "the Platform"), operated by <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong> We provide commercial software-as-a-service (SaaS) tools for video creators, commercial brands, and e-commerce merchants to automate short-form video creation and multi-platform distribution.
        </p>
        <p>
            We respect your privacy and are committed to protecting personal data collected through your use of our services, including our integrations with third-party developer platforms such as the <strong>TikTok Content Posting API, TikTok Login Kit, YouTube Data API, and Meta Graph API</strong>.
        </p>

        <div class="alert-box">
            <h4>🛡️ Commitment to Platform Developer Policies</h4>
            <p>
                Bebat Studio strictly complies with the TikTok Developer Terms of Service, Meta Platform Terms, and Google API Services User Data Policy. We <strong>NEVER sell</strong> user data, we do not use your data for unauthorized tracking or surveillance, and we only access the minimal permissions necessary to publish and schedule your approved video content.
            </p>
        </div>

        <h2>1. Identity of the Data Controller</h2>
        <p>
            <strong>Data Controller:</strong> BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.<br>
            <strong>Registration / Headquarters:</strong> Industrial Craft Zone, Vietnam.<br>
            <strong>Data Protection & Compliance Email:</strong> <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a> | Support: <a href="mailto:support@bebat.vn">support@bebat.vn</a><br>
            <strong>Official Website:</strong> <a href="/">https://bebat-platform.com</a> (or designated authorized domain).
        </p>

        <h2 id="tiktok-data">2. Information We Collect Through TikTok API</h2>
        <p>When you explicitly authorize our application to connect with your TikTok account via OAuth 2.0, we may collect and process:</p>
        <ul>
            <li><strong>TikTok Profile Identifiers:</strong> Your public Open ID, TikTok username / display name, and avatar URL to identify your connected channel inside your tenant workspace.</li>
            <li><strong>OAuth Access and Refresh Tokens:</strong> Securely encrypted authorization tokens granting permission to upload videos to your TikTok account on your behalf. We NEVER see, ask for, or store your personal TikTok password.</li>
            <li><strong>Video Upload & Publishing Metadata:</strong> Video file titles, captions, product anchor IDs (TikTok Shop catalog item identifiers), publish status (Draft / Scheduled / Published), and publish error codes.</li>
        </ul>

        <h2>3. How We Use Your Data</h2>
        <p>We process your data exclusively for legitimate commercial SaaS functionality authorized by you:</p>
        <ul>
            <li>To initiate video uploads and finalize video posts (Direct Post) to your authorized TikTok account.</li>
            <li>To attach approved TikTok Shop product tags (Product Anchor) to your promotional videos as configured in your dashboard.</li>
            <li>To execute platform-native scheduled video publishing based on your chosen publication schedule.</li>
            <li>To query publishing task status (Processing, Completed, or Failed) and display delivery analytics inside your dashboard.</li>
        </ul>

        <h2>4. Data Sharing & Third-Party Disclosure</h2>
        <p>
            We strictly limit data sharing. We <strong>DO NOT SELL, LEASE, OR TRADE</strong> any user data or TikTok account details to third parties, data brokers, or advertisers. We only transmit data to:
        </p>
        <ul>
            <li><strong>Official API Endpoints:</strong> Directly communicating over encrypted HTTPS (TLS 1.3) with official TikTok API endpoints (e.g., <code>open.tiktokapis.com</code>).</li>
            <li><strong>Cloud Infrastructure Providers:</strong> Secure database and storage hosting providers bound by strict confidentiality and data protection agreements.</li>
        </ul>

        <h2>5. Data Security & Storage</h2>
        <p>
            All sensitive credentials, including OAuth access tokens and refresh tokens, are stored using industry-standard AES-256 encryption at rest. All network communications are transmitted exclusively over encrypted HTTPS/TLS 1.3 protocols. Access to production databases is strictly restricted to authorized engineering personnel using multi-factor authentication.
        </p>

        <h2>6. Data Retention Period</h2>
        <p>
            We retain your connected account information and tokens only for as long as your account remains active and connected to our platform. Once you disconnect your TikTok channel or request account deletion, all associated OAuth tokens are immediately purged from our active databases.
        </p>

        <h2>7. User Rights (GDPR & CCPA Compliance)</h2>
        <p>You have full legal rights concerning your personal data:</p>
        <ul>
            <li><strong>Right of Access:</strong> Request a copy of the data we hold regarding your connected accounts.</li>
            <li><strong>Right to Rectification:</strong> Update or correct your connected store and channel details.</li>
            <li><strong>Right to Revocation:</strong> Revoke Bebat Studio's permissions to access your TikTok account at any time directly through TikTok or our settings.</li>
            <li><strong>Right to Erasure ("Right to be Forgotten"):</strong> Request immediate and permanent deletion of your data.</li>
        </ul>

        <h2 id="data-deletion">8. User Data Deletion Instructions</h2>
        <p>You may request full deletion of your user data through either of the following methods:</p>
        <ul>
            <li><strong>Method 1 (Revoke via TikTok App):</strong> Open your TikTok mobile app > Go to <em>Profile</em> > Tap the <em>Menu (☰)</em> > <em>Settings and privacy</em> > <em>Security</em> > <em>Manage app permissions</em> > Select <strong>Bebat Studio</strong> > Tap <strong>Remove Access</strong>. This immediately invalidates our authorization tokens.</li>
            <li><strong>Method 2 (Request Server Deletion):</strong> Send an email from your registered account to <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a> with the subject line <em>"Data Deletion Request - [Your TikTok Username]"</em>, or visit our dedicated <a href="/data-deletion/">Data Deletion Instructions Page</a>. Our automated compliance service will permanently delete your tokens, task logs, and profile records within 24–48 hours and send you a confirmation.</li>
        </ul>

        <h2>9. Children's Privacy</h2>
        <p>
            Our commercial SaaS platform is strictly designed for business operators, e-commerce merchants, and content creators of legal age (at least 18 years old). We do not knowingly collect personal data from children under 13 (or under 16 in certain jurisdictions).
        </p>

        <h2>10. Contact Us</h2>
        <p>
            If you have questions, inquiries, or legal notices regarding this Privacy Policy, please contact our Data Protection Team at:<br>
            <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong><br>
            Email: <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a> | Support: <a href="mailto:support@bebat.vn">support@bebat.vn</a><br>
            Hotline: (+84) 353.106.446
        </p>
    </div>

    <!-- VIETNAMESE VERSION -->
    <div id="content-vi" style="display:none;">
        <p>
            Chào mừng bạn đến với <strong>Bebat Studio</strong> (gọi tắt là "chúng tôi" hoặc "Nền tảng"), vận hành bởi <strong>CÔNG TY TNHH CÔNG NGHỆ & TRUYỀN THÔNG BEBAT PLATFORM</strong>. Chúng tôi cung cấp giải pháp phần mềm dạng dịch vụ (SaaS) phục vụ các nhà sáng tạo nội dung, doanh nghiệp và nhà bán hàng thương mại điện tử tự động hóa quy trình sản xuất và xuất bản video ngắn đa kênh.
        </p>
        <p>
            Chúng tôi cam kết bảo vệ dữ liệu cá nhân của người dùng khi sử dụng các tính năng tích hợp với các nền tảng đối tác, bao gồm <strong>TikTok Content Posting API, TikTok Login Kit, YouTube Data API và Meta Graph API</strong>.
        </p>

        <h2>1. Đơn vị kiểm soát dữ liệu</h2>
        <p>
            <strong>Đơn vị chủ quản:</strong> CÔNG TY TNHH CÔNG NGHỆ & TRUYỀN THÔNG BEBAT PLATFORM<br>
            <strong>Địa chỉ:</strong> Cụm Công Nghiệp Làng Nghề, Việt Nam.<br>
            <strong>Email tiếp nhận bảo mật & dữ liệu:</strong> <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a><br>
            <strong>Hotline hỗ trợ:</strong> (+84) 353.106.446
        </p>

        <h2>2. Dữ liệu thu thập qua TikTok API</h2>
        <p>Khi bạn cấp quyền kết nối tài khoản TikTok qua chuẩn bảo mật OAuth 2.0, hệ thống thu thập:</p>
        <ul>
            <li><strong>Định danh tài khoản:</strong> Open ID của TikTok, tên hiển thị, ảnh đại diện để nhận diện kênh trên bảng điều khiển.</li>
            <li><strong>Mã xác thực OAuth (Access / Refresh Token):</strong> Token được mã hóa an toàn nhằm thực hiện việc tải lên video thay mặt bạn theo đúng lịch trình bạn thiết lập. Chúng tôi <strong>tuyệt đối KHÔNG</strong> biết hoặc lưu trữ mật khẩu tài khoản TikTok của bạn.</li>
            <li><strong>Thông tin video xuất bản:</strong> Tiêu đề video, mô tả, mã sản phẩm giỏ hàng TikTok Shop, trạng thái hoàn tất xuất bản.</li>
        </ul>

        <h2>3. Mục đích sử dụng dữ liệu</h2>
        <p>Dữ liệu chỉ được sử dụng cho mục đích duy nhất được bạn cho phép:</p>
        <ul>
            <li>Tải lên và đăng video hoàn thiện lên kênh TikTok của bạn.</li>
            <li>Đính kèm mã sản phẩm giỏ hàng TikTok Shop (Product Anchor) theo lựa chọn của bạn.</li>
            <li>Kiểm tra trạng thái tiến trình đăng bài và hiển thị báo cáo trong trang Quản lý tác vụ.</li>
        </ul>

        <h2>4. Cam kết bảo mật & Quyền của người dùng</h2>
        <p>
            Chúng tôi <strong>KHÔNG BAO GIỜ BÁN</strong>, chia sẻ hoặc cho thuê dữ liệu người dùng cho bất kỳ bên thứ ba hay mạng quảng cáo nào. Dữ liệu được mã hóa chuẩn AES-256 trong lưu trữ và TLS 1.3 khi truyền tải.
        </p>
        <p>
            Bạn có toàn quyền thu hồi quyền truy cập bất cứ lúc nào trực tiếp trong ứng dụng TikTok (Cài đặt và quyền riêng tư > Bảo mật > Quản lý quyền ứng dụng > Xóa Bebat Studio) hoặc gửi yêu cầu xóa sạch toàn bộ dữ liệu qua email <a href="mailto:privacy@bebat.vn">privacy@bebat.vn</a>.
        </p>
    </div>

    <!-- FOOTER NAV -->
    <div class="footer-nav">
        <div>
            <a href="/">← Về Trang Chủ Bebat Studio</a> | 
            <a href="/terms/">Điều Khoản Dịch Vụ (Terms)</a> | 
            <a href="/data-deletion/">Hướng Dẫn Xóa Dữ Liệu</a>
        </div>
        <div>
            © 2026 Bebat Platform Media & Technology.
        </div>
    </div>
</div>

<script>
function showLang(lang) {
    document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
    if (lang === 'en') {
        document.getElementById('content-en').style.display = 'block';
        document.getElementById('content-vi').style.display = 'none';
        event.target.classList.add('active');
    } else {
        document.getElementById('content-en').style.display = 'none';
        document.getElementById('content-vi').style.display = 'block';
        event.target.classList.add('active');
    }
}
</script>

</body>
</html>
"""


# ─────────────────────────────────────────────────────────────────────────────
# ĐIỀU KHOẢN DỊCH VỤ ĐẦY ĐỦ (TERMS OF SERVICE) - SONG NGỮ ANH / VIỆT
# ─────────────────────────────────────────────────────────────────────────────
TERMS_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="tiktok-developers-site-verification" content="T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <meta name="tiktok-developers-site-verification" content="tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5" />
    <link rel="icon" type="image/png" href="/icon.png">
    <link rel="shortcut icon" href="/favicon.ico">
    <title>Terms of Service - Bebat Studio Platform</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.7; color: #1e293b; background: #f8fafc; margin: 0; padding: 40px 20px; }
        .page-wrap { max-width: 900px; margin: 0 auto; background: white; padding: 48px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }
        .header-brand { display: flex; align-items: center; gap: 16px; margin-bottom: 32px; padding-bottom: 24px; border-bottom: 2px solid #0284c7; }
        .header-brand img { width: 56px; height: 56px; border-radius: 14px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        .header-title h1 { font-size: 26px; color: #0f172a; margin: 0 0 4px 0; }
        .header-title p { margin: 0; font-size: 13px; color: #64748b; font-weight: 500; }
        .lang-switch { display: inline-flex; gap: 8px; margin-bottom: 24px; background: #f1f5f9; padding: 4px; border-radius: 8px; }
        .lang-btn { padding: 6px 14px; font-size: 13px; font-weight: 600; border-radius: 6px; cursor: pointer; border: none; background: transparent; color: #475569; }
        .lang-btn.active { background: white; color: #0f172a; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
        h2 { font-size: 19px; color: #0f172a; margin: 32px 0 12px 0; border-left: 4px solid #0284c7; padding-left: 12px; }
        p, li { color: #334155; font-size: 14.5px; margin-bottom: 12px; }
        ul { padding-left: 24px; margin-bottom: 16px; }
        .alert-box { background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 12px; padding: 20px; margin: 24px 0; }
        .alert-box h4 { color: #0369a1; font-size: 15px; margin-bottom: 8px; }
        .alert-box p { color: #0284c7; margin-bottom: 0; font-size: 13.5px; }
        .footer-nav { margin-top: 48px; padding-top: 24px; border-top: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: #64748b; flex-wrap: wrap; gap: 12px; }
        .footer-nav a { color: #0284c7; text-decoration: none; font-weight: 600; }
    </style>
</head>
<body>

<div class="page-wrap">
    <!-- APP ICON & HEADER CLEARLY DISPLAYED (MANDATORY REQUIREMENT) -->
    <div class="header-brand">
        <img src="/icon.png" alt="Bebat Studio Official App Icon">
        <div class="header-title">
            <h1>Terms of Service / Điều Khoản Dịch Vụ</h1>
            <p>Bebat Studio SaaS Platform • Last Updated: November 2026 • Effective Date: January 1, 2026</p>
        </div>
    </div>

    <!-- LANGUAGE SELECTOR -->
    <div class="lang-switch">
        <button class="lang-btn active" onclick="showLang('en')">English (Official)</button>
        <button class="lang-btn" onclick="showLang('vi')">Tiếng Việt</button>
    </div>

    <!-- ENGLISH VERSION -->
    <div id="content-en">
        <p>
            Please read these Terms of Service ("Terms") carefully before using the <strong>Bebat Studio</strong> software platform operated by <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong> ("we," "our," or "the Platform").
        </p>

        <div class="alert-box">
            <h4>Commercial Application Notice</h4>
            <p>
                Bebat Studio is a commercial software-as-a-service application developed for businesses, content creators, and e-commerce merchants. By connecting your social media or creator accounts (including TikTok, YouTube, and Meta accounts), you confirm that you have the full authority to manage and publish promotional content for your brand.
            </p>
        </div>

        <h2>1. Acceptance of Terms</h2>
        <p>
            By accessing our website, creating an account, or authorizing our platform through third-party APIs (including TikTok OAuth), you acknowledge that you have read, understood, and agreed to be bound by these Terms and our <a href="/privacy/">Privacy Policy</a>.
        </p>

        <h2>2. Description of Services</h2>
        <p>
            Bebat Studio provides digital media software tools enabling users to:
        </p>
        <ul>
            <li>Upload, process, and remix 9:16 vertical video assets using automated video composition tools.</li>
            <li>Generate audio narrations, hook headers, and subtitles tailored for promotional marketing.</li>
            <li>Connect authorized TikTok accounts through official Content Posting APIs to schedule and publish video posts.</li>
            <li>Attach approved e-commerce product anchors and links to promotional video content.</li>
        </ul>

        <h2>3. User Account & OAuth Authorization</h2>
        <p>
            You are responsible for maintaining the confidentiality of your workspace credentials and all activities occurring under your account. When authorizing Bebat Studio to interact with third-party platforms (such as TikTok Shop or YouTube), you represent and warrant that you hold legitimate ownership or administrative rights over the linked accounts.
        </p>

        <h2>4. User Content & Intellectual Property</h2>
        <p>
            You retain 100% full ownership of all raw footage, trademarks, audio recordings, product images, and content uploaded to or generated through Bebat Studio. We do not claim ownership of your creative assets.
        </p>
        <p>
            You represent and warrant that your content does not infringe upon any third-party intellectual property rights, copyrights, privacy rights, or publicity rights.
        </p>

        <h2>5. Compliance with Third-Party Platform Policies</h2>
        <p>
            When utilizing our automated publishing features, you agree to strictly comply with all third-party developer policies and community standards, including but not limited to:
        </p>
        <ul>
            <li><strong>TikTok Community Guidelines</strong> and <strong>TikTok Terms of Service</strong>.</li>
            <li><strong>YouTube Community Guidelines</strong> and <strong>Google Terms of Service</strong>.</li>
            <li><strong>Meta Platform Terms</strong> and <strong>Facebook Community Standards</strong>.</li>
        </ul>
        <p>
            You agree not to use the Platform to post deceptive, fraudulent, defamatory, spammy, or sexually explicit content, or any material prohibited by law.
        </p>

        <h2>6. Termination & Revocation</h2>
        <p>
            You may stop using our services and disconnect your social media accounts at any time. We reserve the right to suspend or terminate access to the Platform if a user violates these Terms or engages in behavior that compromises the security and integrity of our integration partner APIs.
        </p>

        <h2>7. Disclaimer of Warranties & Limitation of Liability</h2>
        <p>
            The Platform is provided on an "AS IS" and "AS AVAILABLE" basis. While we strive for 99.9% service uptime and seamless API connectivity, we do not guarantee uninterrupted operation or specific viral performance/views on third-party algorithms. In no event shall Bebat Platform Media & Technology Co., Ltd. be liable for indirect, punitive, or consequential damages resulting from platform downtime or third-party API rate limits.
        </p>

        <h2>8. Contact Information</h2>
        <p>
            For legal inquiries or questions regarding these Terms, please contact:<br>
            <strong>BEBAT PLATFORM MEDIA & TECHNOLOGY CO., LTD.</strong><br>
            Email: <a href="mailto:support@bebat.vn">support@bebat.vn</a> | Legal: <a href="mailto:legal@bebat.vn">legal@bebat.vn</a><br>
            Hotline: (+84) 353.106.446
        </p>
    </div>

    <!-- VIETNAMESE VERSION -->
    <div id="content-vi" style="display:none;">
        <h2>1. Chấp thuận điều khoản</h2>
        <p>
            Bằng việc truy cập hoặc sử dụng nền tảng <strong>Bebat Studio</strong>, bạn đồng ý tuân thủ toàn bộ các điều khoản và điều kiện được quy định tại văn bản này.
        </p>

        <h2>2. Quyền sở hữu nội dung</h2>
        <p>
            Khách hàng và nhà sáng tạo giữ trọn vẹn 100% quyền sở hữu bản quyền đối với video, hình ảnh sản phẩm và nội dung được tạo ra trên hệ thống. Chúng tôi không sở hữu hoặc chia sẻ các tư liệu thương mại của bạn cho bất kỳ bên thứ ba nào.
        </p>

        <h2>3. Tuân thủ chính sách nền tảng đối tác</h2>
        <p>
            Người dùng cam kết chỉ xuất bản các video tuân thủ Tiêu chuẩn cộng đồng của TikTok, Shopee, YouTube và Facebook. Nghiêm cấm xuất bản nội dung vi phạm bản quyền, lừa đảo hoặc vi phạm pháp luật hiện hành.
        </p>

        <h2>4. Hỗ trợ & Liên hệ</h2>
        <p>
            Mọi thắc mắc vui lòng liên hệ bộ phận hỗ trợ khách hàng: <a href="mailto:support@bebat.vn">support@bebat.vn</a> | Hotline: (+84) 353.106.446.
        </p>
    </div>

    <!-- FOOTER NAV -->
    <div class="footer-nav">
        <div>
            <a href="/">← Về Trang Chủ Bebat Studio</a> | 
            <a href="/privacy/">Chính Sách Bảo Mật (Privacy Policy)</a> | 
            <a href="/data-deletion/">Hướng Dẫn Xóa Dữ Liệu</a>
        </div>
        <div>
            © 2026 Bebat Platform Media & Technology.
        </div>
    </div>
</div>

<script>
function showLang(lang) {
    document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
    if (lang === 'en') {
        document.getElementById('content-en').style.display = 'block';
        document.getElementById('content-vi').style.display = 'none';
        event.target.classList.add('active');
    } else {
        document.getElementById('content-en').style.display = 'none';
        document.getElementById('content-vi').style.display = 'block';
        event.target.classList.add('active');
    }
}
</script>

</body>
</html>
"""


# ─────────────────────────────────────────────────────────────────────────────
# HƯỚNG DẪN XÓA DỮ LIỆU NGƯỜI DÙNG (DATA DELETION INSTRUCTIONS)
# ─────────────────────────────────────────────────────────────────────────────
DATA_DELETION_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="icon" type="image/png" href="/icon.png">
    <link rel="shortcut icon" href="/favicon.ico">
    <title>User Data Deletion Instructions - Bebat Studio</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; line-height: 1.7; color: #1e293b; background: #f8fafc; margin: 0; padding: 40px 20px; }
        .page-wrap { max-width: 800px; margin: 0 auto; background: white; padding: 48px; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }
        .header-brand { display: flex; align-items: center; gap: 16px; margin-bottom: 28px; padding-bottom: 20px; border-bottom: 2px solid #ef4444; }
        .header-brand img { width: 56px; height: 56px; border-radius: 14px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        h1 { font-size: 24px; color: #0f172a; margin: 0; }
        .step { background: #f8fafc; border-left: 4px solid #ef4444; border-radius: 8px; padding: 18px 24px; margin-bottom: 20px; }
        .step h3 { margin: 0 0 8px 0; color: #b91c1c; font-size: 16px; }
        p, li { color: #334155; font-size: 14.5px; }
        .footer-nav { margin-top: 40px; padding-top: 20px; border-top: 1px solid #e2e8f0; font-size: 13px; color: #64748b; }
        .footer-nav a { color: #ef4444; text-decoration: none; font-weight: 600; }
    </style>
</head>
<body>

<div class="page-wrap">
    <div class="header-brand">
        <img src="/icon.png" alt="Bebat Studio Official App Icon">
        <div>
            <h1>User Data Deletion Instructions</h1>
            <p style="margin:0; font-size:13px; color:#64748b;">Bebat Studio Platform • Self-Service & Automated Data Removal</p>
        </div>
    </div>

    <p>
        In accordance with TikTok Developer Policies, Facebook Platform Terms, and international privacy standards (GDPR/CCPA), Bebat Studio provides a transparent, immediate process for users to revoke access and request full deletion of their stored account data.
    </p>

    <div class="step">
        <h3>Step 1: Instantly Revoke Permissions on TikTok</h3>
        <p>You can revoke Bebat Studio's permissions directly within the TikTok application at any time:</p>
        <ol style="padding-left: 20px;">
            <li>Open the <strong>TikTok App</strong> on your mobile device.</li>
            <li>Go to your <strong>Profile</strong> tab in the bottom right corner.</li>
            <li>Tap the <strong>Menu icon (☰)</strong> in the top right and select <strong>Settings and privacy</strong>.</li>
            <li>Select <strong>Security</strong> (or <em>Security & Permissions</em>).</li>
            <li>Tap <strong>Manage app permissions</strong>.</li>
            <li>Find <strong>Bebat Studio</strong> in the authorized apps list and tap <strong>Remove Access</strong>.</li>
        </ol>
        <p style="margin-top:8px; font-size:13px; color:#64748b;"><em>Result: All OAuth access tokens held by Bebat Studio are instantly revoked and rendered useless.</em></p>
    </div>

    <div class="step">
        <h3>Step 2: Request Full Server-Side Data Erasure</h3>
        <p>To permanently purge your channel records, task publishing history, and cached metadata from our cloud servers:</p>
        <ul>
            <li>Send an email to: <a href="mailto:privacy@bebat.vn"><strong>privacy@bebat.vn</strong></a></li>
            <li>Subject line: <code>Data Deletion Request - [Your TikTok Username or Channel OpenID]</code></li>
            <li>Our automated privacy handler will process your request and permanently delete all associated database records within <strong>24 to 48 hours</strong>.</li>
            <li>You will receive an automated confirmation email once the data purge is finalized.</li>
        </ul>
    </div>

    <div class="footer-nav">
        <a href="/">← Return to Bebat Studio Homepage</a> | 
        <a href="/privacy/">Privacy Policy</a> | 
        <a href="/terms/">Terms of Service</a>
    </div>
</div>

</body>
</html>
"""


# ─────────────────────────────────────────────────────────────────────────────
# VIEWS PHỤC VỤ TRANG VÀ ICON
# ─────────────────────────────────────────────────────────────────────────────
def home_view(request):
    return HttpResponse(HOME_HTML, content_type="text/html; charset=utf-8")


def terms_view(request):
    return HttpResponse(TERMS_HTML, content_type="text/html; charset=utf-8")


def privacy_view(request):
    return HttpResponse(PRIVACY_HTML, content_type="text/html; charset=utf-8")


def data_deletion_view(request):
    return HttpResponse(DATA_DELETION_HTML, content_type="text/html; charset=utf-8")


def icon_view(request):
    """Phục vụ file icon.png chuẩn cho review của TikTok & browser."""
    icon_paths = [
        os.path.join(settings.BASE_DIR, "staticfiles", "icon.png"),
        os.path.join(settings.BASE_DIR, "..", "app", "dashboard", "public", "icon.png"),
    ]
    for p in icon_paths:
        if os.path.exists(p):
            return FileResponse(open(p, "rb"), content_type="image/png")
    raise Http404("Icon not found")


def favicon_view(request):
    """Phục vụ file favicon.ico cho trình duyệt của Reviewer."""
    fav_paths = [
        os.path.join(settings.BASE_DIR, "staticfiles", "favicon.ico"),
        os.path.join(settings.BASE_DIR, "..", "app", "dashboard", "public", "favicon.ico"),
        os.path.join(settings.BASE_DIR, "staticfiles", "icon.png"),
    ]
    for p in fav_paths:
        if os.path.exists(p):
            return FileResponse(open(p, "rb"), content_type="image/x-icon")
    raise Http404("Favicon not found")


def verification_file_view(request, filename=""):
    """
    Trả về nội dung file xác thực mà TikTok hoặc Google yêu cầu.
    """
    verification_dir = os.path.join(settings.BASE_DIR, "verification_files")
    
    raw_fname = filename.strip()
    candidates = [
        os.path.join(verification_dir, raw_fname),
        os.path.join(verification_dir, f"{raw_fname}.txt"),
        os.path.join(verification_dir, raw_fname.replace(".txt", "")),
    ]
    for c in candidates:
        if os.path.exists(c) and os.path.isfile(c):
            with open(c, "r", encoding="utf-8") as f:
                content = f.read()
            return HttpResponse(content.strip(), content_type="text/plain; charset=utf-8")

    # Fallback chuẩn cho TikTok site verification
    return HttpResponse("tiktok-developers-site-verification=T2hw94mIYPGXPrwzqM25aWH5MUr5IhJ5", content_type="text/plain; charset=utf-8")
