"""
LegalTech Hub - Unified Marketing & Sales Platform for Legal AI Products
Optimized for WhatsApp group marketing and referral-based sales
"""

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import uuid
import hashlib
import secrets

app = FastAPI(
    title="LegalTech Hub",
    description="AI-powered legal tools for solo practitioners",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# PRODUCT CATALOG
# ============================================================================

PRODUCTS = {
    "legaldraft": {
        "id": "legaldraft",
        "name": "LegalDraft AI",
        "tagline": "Generate legal documents in seconds, not hours",
        "description": "AI-powered document generation from templates. Create motions, contracts, NDAs, and more with just a few clicks.",
        "icon": "📄",
        "category": "Document Automation",
        "features": [
            "50+ pre-built legal templates",
            "AI-powered field suggestions",
            "Batch document generation",
            "Custom template builder",
            "Export to Word, PDF, or direct e-file"
        ],
        "pain_points": [
            "Spending 2-4 hours drafting standard documents",
            "Copy-pasting from old templates and missing fields",
            "Inconsistent formatting across documents"
        ],
        "roi": "Save 10+ hours per week on document drafting",
        "pricing": {
            "starter": {"price": 99, "period": "month", "users": 1, "documents": 50},
            "professional": {"price": 199, "period": "month", "users": 3, "documents": "unlimited"},
            "firm": {"price": 399, "period": "month", "users": 10, "documents": "unlimited"}
        },
        "trial_days": 14,
        "demo_url": "/demo/legaldraft",
        "port": 8001,
        "popular": True
    },
    "referralmatch": {
        "id": "referralmatch",
        "name": "ReferralMatch AI",
        "tagline": "Stop asking the WhatsApp group - get instant attorney matches",
        "description": "AI-powered referral matching platform. Find the right attorney for any case in seconds, and track referral fees automatically.",
        "icon": "🤝",
        "category": "Referral Management",
        "features": [
            "Instant attorney matching by practice area",
            "Jurisdiction and language filtering",
            "Automatic referral fee tracking",
            "Built-in payment splitting",
            "Conflict checking integration"
        ],
        "pain_points": [
            "Asking the group chat and waiting for responses",
            "Losing track of referral fees owed",
            "Not knowing who handles specific practice areas"
        ],
        "roi": "Convert referrals 3x faster, never lose a referral fee",
        "pricing": {
            "free": {"price": 0, "period": "month", "referrals": 5, "fee_tracking": False},
            "professional": {"price": 49, "period": "month", "referrals": "unlimited", "fee_tracking": True},
            "percentage": {"price": "10%", "period": "per referral", "note": "Of collected referral fees"}
        },
        "trial_days": 30,
        "demo_url": "/demo/referralmatch",
        "port": 8002,
        "popular": True
    },
    "casefinder": {
        "id": "casefinder",
        "name": "CaseFinder AI",
        "tagline": "Legal research in plain English",
        "description": "AI-powered legal research assistant. Ask questions in plain English, get relevant cases with AI summaries.",
        "icon": "🔍",
        "category": "Legal Research",
        "features": [
            "Natural language case search",
            "AI-generated case summaries",
            "Research memo generation",
            "Citation verification",
            "Integrates with Westlaw/Lexis"
        ],
        "pain_points": [
            "Spending hours on Westlaw/Lexis",
            "Missing relevant precedents",
            "Paying per-search fees"
        ],
        "roi": "Cut research time by 70%",
        "pricing": {
            "starter": {"price": 149, "period": "month", "searches": 100},
            "professional": {"price": 249, "period": "month", "searches": "unlimited"},
            "firm": {"price": 499, "period": "month", "searches": "unlimited", "users": 5}
        },
        "trial_days": 7,
        "demo_url": "/demo/casefinder",
        "port": 8003,
        "popular": False
    },
    "intakebot": {
        "id": "intakebot",
        "name": "IntakeBot AI",
        "tagline": "Qualify leads while you sleep",
        "description": "24/7 AI chatbot for client intake. Qualifies leads, collects information, checks conflicts, and schedules consultations automatically.",
        "icon": "🤖",
        "category": "Client Intake",
        "features": [
            "24/7 automated client intake",
            "Practice area-specific questionnaires",
            "Lead qualification scoring",
            "Automatic conflict checking",
            "Calendar integration for scheduling",
            "SMS and email follow-ups"
        ],
        "pain_points": [
            "Missing leads after hours",
            "Spending time on unqualified prospects",
            "Manual intake data entry"
        ],
        "roi": "Capture 3x more leads, qualify automatically",
        "pricing": {
            "starter": {"price": 149, "period": "month", "leads": 50},
            "professional": {"price": 299, "period": "month", "leads": "unlimited"},
            "enterprise": {"price": 499, "period": "month", "leads": "unlimited", "custom_flows": True}
        },
        "trial_days": 14,
        "demo_url": "/demo/intakebot",
        "port": 8004,
        "popular": True
    },
    "collectai": {
        "id": "collectai",
        "name": "CollectAI",
        "tagline": "Get paid faster with AI-powered collections",
        "description": "Automated billing, invoicing, and collections. AI predicts at-risk accounts and sends smart payment reminders.",
        "icon": "💰",
        "category": "Billing & Collections",
        "features": [
            "Automated invoice generation",
            "AI-powered collection reminders",
            "Payment risk prediction",
            "Payment plan management",
            "AR aging analysis",
            "Accept payments via text"
        ],
        "pain_points": [
            "Clients not paying on time",
            "Chasing payments manually",
            "High accounts receivable"
        ],
        "roi": "Reduce AR by 40%, get paid 2x faster",
        "pricing": {
            "starter": {"price": 99, "period": "month", "invoices": 50},
            "professional": {"price": 199, "period": "month", "invoices": "unlimited"},
            "percentage": {"price": "1%", "period": "of collected", "note": "Only pay when you collect"}
        },
        "trial_days": 14,
        "demo_url": "/demo/collectai",
        "port": 8005,
        "popular": False
    },
    "fileright": {
        "id": "fileright",
        "name": "FileRight AI",
        "tagline": "Never miss a deadline again",
        "description": "Automated e-filing and deadline management. Calculate deadlines automatically, file with one click, track service.",
        "icon": "📁",
        "category": "E-Filing & Deadlines",
        "features": [
            "One-click e-filing (NYSCEF, ECF, NJ eCourts)",
            "Automatic deadline calculation",
            "Court rule compliance checking",
            "Service tracking & affidavits",
            "Calendar integration"
        ],
        "pain_points": [
            "Manual deadline calculations",
            "Risk of missing SOL or response dates",
            "Formatting documents for different courts"
        ],
        "roi": "Prevent malpractice, save 5+ hours/week",
        "pricing": {
            "starter": {"price": 79, "period": "month", "filings": 20},
            "professional": {"price": 149, "period": "month", "filings": "unlimited"},
            "per_filing": {"price": 5, "period": "per filing", "note": "Pay as you go"}
        },
        "trial_days": 14,
        "demo_url": "/demo/fileright",
        "port": 8006,
        "popular": False
    }
}

# Bundle pricing for WhatsApp group
BUNDLES = {
    "solo_essentials": {
        "name": "Solo Essentials Bundle",
        "description": "Everything a solo practitioner needs",
        "products": ["legaldraft", "intakebot", "collectai"],
        "regular_price": 447,
        "bundle_price": 299,
        "savings": 148,
        "discount_percent": 33,
        "tagline": "Most popular for solo practitioners"
    },
    "full_suite": {
        "name": "Full Suite Bundle",
        "description": "All 6 products - complete practice automation",
        "products": ["legaldraft", "referralmatch", "casefinder", "intakebot", "collectai", "fileright"],
        "regular_price": 924,
        "bundle_price": 499,
        "savings": 425,
        "discount_percent": 46,
        "tagline": "Best value - automate your entire practice"
    },
    "litigation_pack": {
        "name": "Litigation Pack",
        "description": "For litigators: research, drafting, and filing",
        "products": ["legaldraft", "casefinder", "fileright"],
        "regular_price": 447,
        "bundle_price": 279,
        "savings": 168,
        "discount_percent": 38,
        "tagline": "Perfect for litigation-focused practices"
    }
}

# Special WhatsApp group pricing
WHATSAPP_GROUP_DISCOUNT = {
    "code": "FRUMLAWYERS",
    "discount_percent": 40,
    "valid_until": "2025-03-31",
    "message": "Exclusive 40% off for Frum Lawyers group members!"
}

# ============================================================================
# DATA STORAGE
# ============================================================================

USERS = {}
SUBSCRIPTIONS = {}
TRIALS = {}
REFERRALS = {}
LEADS = {}
DEMO_SESSIONS = {}
WAITLIST = {}
AFFILIATE_LINKS = {}


# ============================================================================
# MODELS
# ============================================================================

class UserSignup(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    firm_name: Optional[str] = None
    practice_areas: List[str] = []
    referral_code: Optional[str] = None
    source: str = "website"  # website, whatsapp, referral, ad


class TrialRequest(BaseModel):
    user_id: str
    product_id: str


class SubscriptionCreate(BaseModel):
    user_id: str
    product_id: str
    plan: str
    payment_method: str = "card"
    promo_code: Optional[str] = None


class LeadCapture(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    interest: str  # product_id or "all"
    source: str = "whatsapp"
    message: Optional[str] = None


class ReferralCreate(BaseModel):
    referrer_id: str
    referee_email: EmailStr
    referee_name: Optional[str] = None
    product_interest: Optional[str] = None


class ContactRequest(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    message: str
    product_interest: Optional[str] = None


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "legaltech-hub", "version": "1.0.0"}


# ----------------------------------------------------------------------------
# Products & Pricing
# ----------------------------------------------------------------------------

@app.get("/products")
async def list_products():
    """List all products with pricing"""
    return {
        "products": list(PRODUCTS.values()),
        "bundles": list(BUNDLES.values()),
        "whatsapp_discount": WHATSAPP_GROUP_DISCOUNT
    }


@app.get("/products/{product_id}")
async def get_product(product_id: str):
    """Get product details"""
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")
    return PRODUCTS[product_id]


@app.get("/pricing")
async def get_pricing(promo_code: Optional[str] = None):
    """Get all pricing with optional promo code"""
    pricing = {
        "products": {
            pid: {
                "name": p["name"],
                "pricing": p["pricing"],
                "trial_days": p["trial_days"]
            }
            for pid, p in PRODUCTS.items()
        },
        "bundles": BUNDLES
    }

    # Apply promo code
    if promo_code:
        if promo_code.upper() == WHATSAPP_GROUP_DISCOUNT["code"]:
            discount = WHATSAPP_GROUP_DISCOUNT["discount_percent"] / 100
            pricing["promo_applied"] = {
                "code": promo_code,
                "discount_percent": WHATSAPP_GROUP_DISCOUNT["discount_percent"],
                "message": WHATSAPP_GROUP_DISCOUNT["message"]
            }
            # Apply discount to all prices
            for pid, p in pricing["products"].items():
                for plan, details in p["pricing"].items():
                    if isinstance(details.get("price"), (int, float)):
                        details["discounted_price"] = round(details["price"] * (1 - discount))
            for bid, b in pricing["bundles"].items():
                b["discounted_price"] = round(b["bundle_price"] * (1 - discount))

    return pricing


@app.get("/bundles")
async def list_bundles():
    """List all bundles"""
    return {"bundles": list(BUNDLES.values())}


# ----------------------------------------------------------------------------
# User Management
# ----------------------------------------------------------------------------

@app.post("/users/signup")
async def user_signup(user: UserSignup, background_tasks: BackgroundTasks):
    """Sign up a new user"""
    user_id = str(uuid.uuid4())[:8]

    # Check for referral
    referrer_id = None
    if user.referral_code:
        for uid, u in USERS.items():
            if u.get("referral_code") == user.referral_code:
                referrer_id = uid
                break

    # Generate user's own referral code
    referral_code = f"REF{user_id.upper()}"

    USERS[user_id] = {
        **user.dict(),
        "id": user_id,
        "referral_code": referral_code,
        "referred_by": referrer_id,
        "created_at": datetime.now().isoformat(),
        "status": "active",
        "subscriptions": [],
        "trials": [],
        "referral_count": 0,
        "referral_earnings": 0.0
    }

    # Track referral
    if referrer_id:
        USERS[referrer_id]["referral_count"] += 1
        REFERRALS[f"{referrer_id}_{user_id}"] = {
            "referrer_id": referrer_id,
            "referee_id": user_id,
            "created_at": datetime.now().isoformat(),
            "status": "pending",
            "commission_earned": 0.0
        }

    # TODO: Send welcome email
    # background_tasks.add_task(send_welcome_email, user)

    return {
        "user_id": user_id,
        "referral_code": referral_code,
        "message": "Welcome! Your account has been created.",
        "next_steps": [
            "Start a free trial of any product",
            "Share your referral code to earn $50 per signup",
            "Use code FRUMLAWYERS for 40% off"
        ]
    }


@app.get("/users/{user_id}")
async def get_user(user_id: str):
    """Get user details"""
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")

    user = USERS[user_id].copy()
    # Add subscription details
    user["active_subscriptions"] = [
        SUBSCRIPTIONS[sid] for sid in user.get("subscriptions", [])
        if sid in SUBSCRIPTIONS and SUBSCRIPTIONS[sid]["status"] == "active"
    ]
    user["active_trials"] = [
        TRIALS[tid] for tid in user.get("trials", [])
        if tid in TRIALS and TRIALS[tid]["status"] == "active"
    ]
    return user


# ----------------------------------------------------------------------------
# Trials
# ----------------------------------------------------------------------------

@app.post("/trials/start")
async def start_trial(request: TrialRequest):
    """Start a free trial"""
    if request.user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")
    if request.product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")

    product = PRODUCTS[request.product_id]
    trial_days = product["trial_days"]

    trial_id = str(uuid.uuid4())[:8]
    start_date = datetime.now()
    end_date = start_date + timedelta(days=trial_days)

    TRIALS[trial_id] = {
        "id": trial_id,
        "user_id": request.user_id,
        "product_id": request.product_id,
        "product_name": product["name"],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "days_remaining": trial_days,
        "status": "active",
        "converted": False
    }

    USERS[request.user_id]["trials"].append(trial_id)

    return {
        "trial_id": trial_id,
        "product": product["name"],
        "trial_days": trial_days,
        "expires": end_date.strftime("%B %d, %Y"),
        "access_url": f"/app/{request.product_id}",
        "message": f"Your {trial_days}-day free trial of {product['name']} has started!"
    }


@app.get("/trials")
async def list_trials(user_id: Optional[str] = None):
    """List trials"""
    trials = list(TRIALS.values())
    if user_id:
        trials = [t for t in trials if t["user_id"] == user_id]
    return {"trials": trials}


# ----------------------------------------------------------------------------
# Subscriptions
# ----------------------------------------------------------------------------

@app.post("/subscriptions")
async def create_subscription(request: SubscriptionCreate):
    """Create a subscription"""
    if request.user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")
    if request.product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")

    product = PRODUCTS[request.product_id]
    if request.plan not in product["pricing"]:
        raise HTTPException(status_code=400, detail="Invalid plan")

    plan_details = product["pricing"][request.plan]
    price = plan_details["price"] if isinstance(plan_details["price"], (int, float)) else 0

    # Apply promo code
    discount = 0
    if request.promo_code:
        if request.promo_code.upper() == WHATSAPP_GROUP_DISCOUNT["code"]:
            discount = WHATSAPP_GROUP_DISCOUNT["discount_percent"]
            price = round(price * (1 - discount / 100))

    sub_id = str(uuid.uuid4())[:8]
    start_date = datetime.now()

    SUBSCRIPTIONS[sub_id] = {
        "id": sub_id,
        "user_id": request.user_id,
        "product_id": request.product_id,
        "product_name": product["name"],
        "plan": request.plan,
        "price": price,
        "original_price": plan_details["price"],
        "discount_applied": discount,
        "promo_code": request.promo_code,
        "status": "active",
        "start_date": start_date.isoformat(),
        "next_billing_date": (start_date + timedelta(days=30)).isoformat(),
        "payment_method": request.payment_method
    }

    USERS[request.user_id]["subscriptions"].append(sub_id)

    # Process referral commission
    user = USERS[request.user_id]
    if user.get("referred_by"):
        referrer_id = user["referred_by"]
        commission = price * 0.20  # 20% commission
        if referrer_id in USERS:
            USERS[referrer_id]["referral_earnings"] += commission
            # Update referral record
            ref_key = f"{referrer_id}_{request.user_id}"
            if ref_key in REFERRALS:
                REFERRALS[ref_key]["status"] = "converted"
                REFERRALS[ref_key]["commission_earned"] = commission

    return {
        "subscription_id": sub_id,
        "product": product["name"],
        "plan": request.plan,
        "price": price,
        "discount_applied": f"{discount}%" if discount else None,
        "message": f"Successfully subscribed to {product['name']}!",
        "access_url": f"/app/{request.product_id}"
    }


@app.get("/subscriptions")
async def list_subscriptions(user_id: Optional[str] = None):
    """List subscriptions"""
    subs = list(SUBSCRIPTIONS.values())
    if user_id:
        subs = [s for s in subs if s["user_id"] == user_id]
    return {"subscriptions": subs}


# ----------------------------------------------------------------------------
# Lead Capture (for WhatsApp marketing)
# ----------------------------------------------------------------------------

@app.post("/leads/capture")
async def capture_lead(lead: LeadCapture):
    """Capture a lead from WhatsApp or other channels"""
    lead_id = str(uuid.uuid4())[:8]

    LEADS[lead_id] = {
        **lead.dict(),
        "id": lead_id,
        "created_at": datetime.now().isoformat(),
        "status": "new",
        "follow_up_count": 0,
        "converted": False
    }

    # Generate personalized response
    product_name = PRODUCTS.get(lead.interest, {}).get("name", "our products")

    response_message = f"""Thanks for your interest, {lead.name}!

I'll reach out shortly to discuss how {product_name} can help your practice.

In the meantime:
🎁 Use code FRUMLAWYERS for 40% off
⏰ Start a free trial: https://legaltechhub.com/trial

Talk soon!"""

    return {
        "lead_id": lead_id,
        "message": "Lead captured successfully",
        "suggested_response": response_message,
        "next_steps": ["Send WhatsApp follow-up", "Schedule demo call"]
    }


@app.get("/leads")
async def list_leads(status: Optional[str] = None, source: Optional[str] = None):
    """List all leads"""
    leads = list(LEADS.values())
    if status:
        leads = [l for l in leads if l["status"] == status]
    if source:
        leads = [l for l in leads if l["source"] == source]

    return {
        "leads": leads,
        "total": len(leads),
        "by_status": {
            s: sum(1 for l in leads if l["status"] == s)
            for s in ["new", "contacted", "qualified", "converted", "lost"]
        }
    }


@app.put("/leads/{lead_id}/status")
async def update_lead_status(lead_id: str, status: str, notes: Optional[str] = None):
    """Update lead status"""
    if lead_id not in LEADS:
        raise HTTPException(status_code=404, detail="Lead not found")

    LEADS[lead_id]["status"] = status
    LEADS[lead_id]["updated_at"] = datetime.now().isoformat()
    if notes:
        LEADS[lead_id]["notes"] = notes

    return LEADS[lead_id]


# ----------------------------------------------------------------------------
# Referral Program
# ----------------------------------------------------------------------------

@app.post("/referrals/create-link")
async def create_referral_link(user_id: str):
    """Create a shareable referral link"""
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")

    user = USERS[user_id]
    referral_code = user["referral_code"]

    link_id = str(uuid.uuid4())[:8]

    AFFILIATE_LINKS[link_id] = {
        "id": link_id,
        "user_id": user_id,
        "referral_code": referral_code,
        "url": f"https://legaltechhub.com/r/{referral_code}",
        "clicks": 0,
        "signups": 0,
        "conversions": 0,
        "created_at": datetime.now().isoformat()
    }

    whatsapp_message = f"""🚀 I've been using LegalTech Hub to automate my practice and it's been a game-changer!

Check it out: https://legaltechhub.com/r/{referral_code}

Use my code {referral_code} for 40% off + we both get $50!

They have:
📄 Document automation
🤝 Referral matching
🤖 24/7 client intake
💰 Smart billing
📁 E-filing automation

Free trials available!"""

    return {
        "referral_code": referral_code,
        "referral_url": f"https://legaltechhub.com/r/{referral_code}",
        "whatsapp_share_message": whatsapp_message,
        "rewards": {
            "per_signup": "$50 credit",
            "per_paid_subscription": "20% commission recurring"
        }
    }


@app.get("/referrals/stats/{user_id}")
async def get_referral_stats(user_id: str):
    """Get referral statistics for a user"""
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")

    user = USERS[user_id]
    user_referrals = [r for r in REFERRALS.values() if r["referrer_id"] == user_id]

    return {
        "referral_code": user["referral_code"],
        "total_referrals": len(user_referrals),
        "converted_referrals": sum(1 for r in user_referrals if r["status"] == "converted"),
        "pending_referrals": sum(1 for r in user_referrals if r["status"] == "pending"),
        "total_earnings": user["referral_earnings"],
        "referrals": user_referrals
    }


# ----------------------------------------------------------------------------
# Demo & Waitlist
# ----------------------------------------------------------------------------

@app.post("/demo/request")
async def request_demo(
    name: str,
    email: EmailStr,
    phone: Optional[str] = None,
    product_interest: Optional[str] = None,
    preferred_time: Optional[str] = None
):
    """Request a product demo"""
    demo_id = str(uuid.uuid4())[:8]

    DEMO_SESSIONS[demo_id] = {
        "id": demo_id,
        "name": name,
        "email": email,
        "phone": phone,
        "product_interest": product_interest,
        "preferred_time": preferred_time,
        "status": "requested",
        "created_at": datetime.now().isoformat()
    }

    return {
        "demo_id": demo_id,
        "message": f"Thanks {name}! We'll reach out within 24 hours to schedule your demo.",
        "next_steps": [
            "Check your email for confirmation",
            "Prepare questions about your practice needs"
        ]
    }


@app.post("/waitlist/join")
async def join_waitlist(email: EmailStr, name: Optional[str] = None, interest: Optional[str] = None):
    """Join the waitlist"""
    WAITLIST[email] = {
        "email": email,
        "name": name,
        "interest": interest,
        "joined_at": datetime.now().isoformat()
    }

    return {
        "message": "You're on the list!",
        "position": len(WAITLIST),
        "promo": "Use code FRUMLAWYERS for 40% off when we launch!"
    }


# ----------------------------------------------------------------------------
# WhatsApp-Specific Endpoints
# ----------------------------------------------------------------------------

@app.get("/whatsapp/product-cards")
async def get_whatsapp_product_cards():
    """Get product information formatted for WhatsApp sharing"""
    cards = []

    for pid, product in PRODUCTS.items():
        price = list(product["pricing"].values())[0]
        price_str = f"${price['price']}/mo" if isinstance(price.get('price'), (int, float)) else price.get('price', 'Free trial')

        card = f"""
{product['icon']} *{product['name']}*
_{product['tagline']}_

✅ {product['features'][0]}
✅ {product['features'][1]}
✅ {product['features'][2]}

💰 Starting at {price_str}
🎁 *40% off with code FRUMLAWYERS*

👉 Try free: legaltechhub.com/{pid}
"""
        cards.append({"product_id": pid, "card": card.strip()})

    return {"cards": cards}


@app.get("/whatsapp/bundle-offer")
async def get_whatsapp_bundle_offer():
    """Get bundle offer formatted for WhatsApp"""
    bundle = BUNDLES["solo_essentials"]
    discount = WHATSAPP_GROUP_DISCOUNT["discount_percent"]
    final_price = round(bundle["bundle_price"] * (1 - discount / 100))

    offer = f"""
🔥 *EXCLUSIVE: Frum Lawyers Group Offer* 🔥

*Solo Essentials Bundle*
Everything you need to automate your practice:

📄 LegalDraft AI - Document generation
🤖 IntakeBot AI - 24/7 client intake
💰 CollectAI - Smart billing & collections

~~$447/mo~~ → ~~${bundle['bundle_price']}/mo~~ → *${final_price}/mo*

That's *{discount + bundle['discount_percent']}% OFF*! 🎉

✅ 14-day free trial
✅ Cancel anytime
✅ $50 for each attorney you refer

Use code: *FRUMLAWYERS*

👉 Start free trial: legaltechhub.com/bundle/solo

_Limited time offer for group members only!_
"""

    return {
        "offer": offer.strip(),
        "bundle_id": "solo_essentials",
        "regular_price": 447,
        "discounted_price": final_price,
        "total_discount": discount + bundle['discount_percent']
    }


@app.get("/whatsapp/testimonial-request")
async def get_testimonial_request():
    """Get template for requesting testimonials"""
    template = """
Hi [NAME]! 👋

Thanks for being a LegalTech Hub subscriber!

Would you mind sharing a quick testimonial about your experience?

Just reply with:
• Which product(s) you use
• How much time you save
• Would you recommend to other attorneys?

In return, you'll get:
🎁 1 month free on your subscription
🔗 Your own 40% off referral link ($50 per signup!)

Thanks for being part of our community!
"""
    return {"template": template.strip()}


# ----------------------------------------------------------------------------
# Contact & Support
# ----------------------------------------------------------------------------

@app.post("/contact")
async def submit_contact(request: ContactRequest):
    """Submit a contact request"""
    contact_id = str(uuid.uuid4())[:8]

    # Store contact request
    return {
        "contact_id": contact_id,
        "message": "Thanks for reaching out! We'll respond within 24 hours.",
        "email": "support@legaltechhub.com",
        "phone": "(212) 555-LEGAL"
    }


# ----------------------------------------------------------------------------
# Analytics & Stats
# ----------------------------------------------------------------------------

@app.get("/stats")
async def get_platform_stats():
    """Get platform statistics"""
    return {
        "users": {
            "total": len(USERS),
            "this_month": sum(1 for u in USERS.values()
                            if u["created_at"][:7] == datetime.now().strftime("%Y-%m"))
        },
        "trials": {
            "total": len(TRIALS),
            "active": sum(1 for t in TRIALS.values() if t["status"] == "active"),
            "converted": sum(1 for t in TRIALS.values() if t["converted"])
        },
        "subscriptions": {
            "total": len(SUBSCRIPTIONS),
            "active": sum(1 for s in SUBSCRIPTIONS.values() if s["status"] == "active"),
            "mrr": sum(s["price"] for s in SUBSCRIPTIONS.values() if s["status"] == "active")
        },
        "leads": {
            "total": len(LEADS),
            "new": sum(1 for l in LEADS.values() if l["status"] == "new"),
            "converted": sum(1 for l in LEADS.values() if l["converted"])
        },
        "referrals": {
            "total": len(REFERRALS),
            "converted": sum(1 for r in REFERRALS.values() if r["status"] == "converted"),
            "total_commissions": sum(r["commission_earned"] for r in REFERRALS.values())
        },
        "products_by_popularity": sorted(
            [{"id": p, "name": PRODUCTS[p]["name"]} for p in PRODUCTS],
            key=lambda x: sum(1 for s in SUBSCRIPTIONS.values() if s["product_id"] == x["id"]),
            reverse=True
        )
    }


# ----------------------------------------------------------------------------
# Product Detail & Demo Pages (HTML)
# ----------------------------------------------------------------------------

@app.get("/demo/{product_id}", response_class=HTMLResponse)
async def demo_page(product_id: str):
    """Product demo/trial signup page"""
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")

    p = PRODUCTS[product_id]
    features_html = ''.join(f'<li>✓ {f}</li>' for f in p['features'])
    pain_points_html = ''.join(f'<li>😩 {pp}</li>' for pp in p['pain_points'])

    # Pricing table
    pricing_html = ""
    for plan, details in p['pricing'].items():
        price = details.get('price', 0)
        price_str = f"${price}" if isinstance(price, (int, float)) else price
        discounted = round(price * 0.6) if isinstance(price, (int, float)) else price
        pricing_html += f"""
        <div class="plan">
            <h4>{plan.title()}</h4>
            <div class="plan-price"><span class="original">{price_str}</span> ${discounted}/mo</div>
            <p>with FRUMLAWYERS code</p>
        </div>
        """

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{p['name']} - Free Trial | LegalTech Hub</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; }}
        .promo-banner {{ background: #f6e05e; color: #744210; padding: 15px; text-align: center; font-weight: bold; }}
        .promo-banner code {{ background: #744210; color: #f6e05e; padding: 3px 10px; border-radius: 4px; }}
        .hero {{ background: linear-gradient(135deg, #1a365d 0%, #2c5282 100%); color: white; padding: 60px 20px; text-align: center; }}
        .hero .icon {{ font-size: 4rem; margin-bottom: 20px; }}
        .hero h1 {{ font-size: 2.5rem; margin-bottom: 10px; }}
        .hero .tagline {{ font-size: 1.25rem; opacity: 0.9; }}
        .container {{ max-width: 900px; margin: 0 auto; padding: 40px 20px; }}
        .section {{ margin-bottom: 40px; }}
        .section h2 {{ color: #1a365d; margin-bottom: 20px; border-bottom: 2px solid #e2e8f0; padding-bottom: 10px; }}
        ul {{ list-style: none; }}
        ul li {{ padding: 10px 0; font-size: 1.1rem; }}
        .trial-box {{ background: #f7fafc; border: 2px solid #2c5282; border-radius: 12px; padding: 40px; text-align: center; margin: 40px 0; }}
        .trial-box h2 {{ color: #2c5282; margin-bottom: 10px; }}
        .trial-box .days {{ font-size: 3rem; color: #2c5282; font-weight: bold; }}
        .trial-form {{ max-width: 400px; margin: 30px auto 0; }}
        .trial-form input {{ width: 100%; padding: 15px; margin-bottom: 15px; border: 1px solid #ccc; border-radius: 6px; font-size: 1rem; }}
        .trial-form button {{ width: 100%; padding: 15px; background: #2c5282; color: white; border: none; border-radius: 6px; font-size: 1.1rem; font-weight: bold; cursor: pointer; }}
        .trial-form button:hover {{ background: #1a365d; }}
        .pricing-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 20px; }}
        .plan {{ background: white; border: 1px solid #e2e8f0; border-radius: 8px; padding: 20px; text-align: center; }}
        .plan h4 {{ color: #1a365d; margin-bottom: 10px; }}
        .plan-price {{ font-size: 1.5rem; font-weight: bold; color: #2c5282; }}
        .plan-price .original {{ text-decoration: line-through; color: #999; font-size: 1rem; }}
        .back-link {{ display: inline-block; margin: 20px 0; color: #2c5282; text-decoration: none; }}
        .roi {{ background: #c6f6d5; color: #22543d; padding: 15px 25px; border-radius: 8px; font-size: 1.2rem; display: inline-block; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="promo-banner">
        🎉 Frum Lawyers Exclusive: <code>FRUMLAWYERS</code> for 40% OFF!
    </div>

    <div class="hero">
        <div class="icon">{p['icon']}</div>
        <h1>{p['name']}</h1>
        <p class="tagline">{p['tagline']}</p>
    </div>

    <div class="container">
        <a href="/" class="back-link">← Back to all products</a>

        <div class="trial-box">
            <h2>Start Your Free Trial</h2>
            <div class="days">{p['trial_days']} Days Free</div>
            <p>No credit card required</p>

            <form class="trial-form" onsubmit="startTrial(event)">
                <input type="text" id="name" placeholder="Your Name" required>
                <input type="email" id="email" placeholder="Email Address" required>
                <input type="tel" id="phone" placeholder="Phone (optional)">
                <input type="hidden" id="product" value="{product_id}">
                <button type="submit">Start Free {p['trial_days']}-Day Trial →</button>
            </form>
            <p style="margin-top: 15px; color: #666;">Then just ${round(list(p['pricing'].values())[0]['price'] * 0.6)}/mo with code FRUMLAWYERS</p>
        </div>

        <div class="roi">{p['roi']}</div>

        <div class="section">
            <h2>Features</h2>
            <ul>{features_html}</ul>
        </div>

        <div class="section">
            <h2>Problems We Solve</h2>
            <ul>{pain_points_html}</ul>
        </div>

        <div class="section">
            <h2>Pricing (40% off with FRUMLAWYERS)</h2>
            <div class="pricing-grid">{pricing_html}</div>
        </div>
    </div>

    <script>
    async function startTrial(e) {{
        e.preventDefault();
        const name = document.getElementById('name').value;
        const email = document.getElementById('email').value;
        const phone = document.getElementById('phone').value;
        const product = document.getElementById('product').value;

        // First signup user
        const signupRes = await fetch('/users/signup', {{
            method: 'POST',
            headers: {{'Content-Type': 'application/json'}},
            body: JSON.stringify({{name, email, phone, source: 'demo_page'}})
        }});
        const user = await signupRes.json();

        // Then start trial
        const trialRes = await fetch('/trials/start', {{
            method: 'POST',
            headers: {{'Content-Type': 'application/json'}},
            body: JSON.stringify({{user_id: user.user_id, product_id: product}})
        }});
        const trial = await trialRes.json();

        alert(`🎉 Welcome ${{name}}!\\n\\nYour ${{trial.trial_days}}-day trial of ${{trial.product}} has started!\\n\\nExpires: ${{trial.expires}}\\n\\nYour referral code: ${{user.referral_code}}\\nShare it to earn $50 per signup!`);

        window.location.href = '/thanks?product=' + product;
    }}
    </script>
</body>
</html>
    """
    return HTMLResponse(content=html)


@app.get("/thanks", response_class=HTMLResponse)
async def thanks_page(product: str = ""):
    """Thank you page after trial signup"""
    product_name = PRODUCTS.get(product, {}).get('name', 'our product')

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome! | LegalTech Hub</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; text-align: center; padding: 60px 20px; background: #f7fafc; }}
        .card {{ max-width: 500px; margin: 0 auto; background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
        h1 {{ color: #22543d; margin-bottom: 20px; }}
        .icon {{ font-size: 4rem; margin-bottom: 20px; }}
        p {{ color: #666; margin-bottom: 15px; }}
        .next-steps {{ background: #f7fafc; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: left; }}
        .next-steps h3 {{ margin-bottom: 10px; color: #1a365d; }}
        .next-steps li {{ padding: 5px 0; }}
        a {{ color: #2c5282; }}
        .btn {{ display: inline-block; background: #2c5282; color: white; padding: 12px 30px; border-radius: 6px; text-decoration: none; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="card">
        <div class="icon">🎉</div>
        <h1>You're all set!</h1>
        <p>Your free trial of <strong>{product_name}</strong> is now active.</p>
        <p>Check your email for login instructions.</p>

        <div class="next-steps">
            <h3>Next Steps:</h3>
            <ul>
                <li>📧 Check your email for access link</li>
                <li>📱 Add our number for WhatsApp support</li>
                <li>💰 Share your referral code to earn $50</li>
                <li>🎁 Use FRUMLAWYERS for 40% off when you subscribe</li>
            </ul>
        </div>

        <a href="/" class="btn">Explore More Products</a>
    </div>
</body>
</html>
    """
    return HTMLResponse(content=html)


@app.get("/product/{product_id}", response_class=HTMLResponse)
async def product_detail_page(product_id: str):
    """Redirect to demo page for product details"""
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product not found")
    # Redirect to demo page which has all details
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=f"/demo/{product_id}")


# ----------------------------------------------------------------------------
# Landing Page HTML
# ----------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def landing_page():
    """Main landing page"""
    products_html = ""
    for pid, p in PRODUCTS.items():
        price = list(p["pricing"].values())[0]
        price_str = f"${price['price']}" if isinstance(price.get('price'), (int, float)) else "Free"

        products_html += f"""
        <div class="product-card" id="{pid}">
            <div class="product-icon">{p['icon']}</div>
            <h3>{p['name']}</h3>
            <p class="tagline">{p['tagline']}</p>
            <ul class="features">
                {''.join(f'<li>✓ {f}</li>' for f in p['features'][:3])}
            </ul>
            <div class="price">From {price_str}/mo</div>
            <div class="buttons">
                <a href="/demo/{pid}" class="btn btn-primary">Try Free</a>
                <a href="/products/{pid}" class="btn btn-secondary">Learn More</a>
            </div>
        </div>
        """

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LegalTech Hub - AI Tools for Solo Practitioners</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; }}

        .hero {{ background: linear-gradient(135deg, #1a365d 0%, #2c5282 100%); color: white; padding: 80px 20px; text-align: center; }}
        .hero h1 {{ font-size: 2.5rem; margin-bottom: 20px; }}
        .hero p {{ font-size: 1.25rem; opacity: 0.9; max-width: 600px; margin: 0 auto 30px; }}

        .promo-banner {{ background: #f6e05e; color: #744210; padding: 15px; text-align: center; font-weight: bold; }}
        .promo-banner code {{ background: #744210; color: #f6e05e; padding: 3px 10px; border-radius: 4px; margin: 0 5px; }}

        .container {{ max-width: 1200px; margin: 0 auto; padding: 40px 20px; }}

        .products-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 30px; margin-top: 40px; }}

        .product-card {{ background: white; border-radius: 12px; padding: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); transition: transform 0.2s; }}
        .product-card:hover {{ transform: translateY(-5px); }}
        .product-icon {{ font-size: 3rem; margin-bottom: 15px; }}
        .product-card h3 {{ font-size: 1.5rem; margin-bottom: 10px; color: #1a365d; }}
        .tagline {{ color: #666; margin-bottom: 20px; }}
        .features {{ list-style: none; margin-bottom: 20px; }}
        .features li {{ padding: 5px 0; color: #444; }}
        .price {{ font-size: 1.25rem; font-weight: bold; color: #2c5282; margin-bottom: 20px; }}

        .buttons {{ display: flex; gap: 10px; }}
        .btn {{ padding: 12px 24px; border-radius: 6px; text-decoration: none; font-weight: 600; text-align: center; flex: 1; }}
        .btn-primary {{ background: #2c5282; color: white; }}
        .btn-primary:hover {{ background: #1a365d; }}
        .btn-secondary {{ background: #e2e8f0; color: #2c5282; }}
        .btn-secondary:hover {{ background: #cbd5e0; }}

        .bundle-section {{ background: #f7fafc; padding: 60px 20px; text-align: center; }}
        .bundle-card {{ background: white; max-width: 500px; margin: 30px auto; padding: 40px; border-radius: 12px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); }}
        .bundle-card h3 {{ font-size: 1.75rem; margin-bottom: 10px; }}
        .bundle-price {{ font-size: 2.5rem; color: #2c5282; margin: 20px 0; }}
        .bundle-price .original {{ text-decoration: line-through; color: #999; font-size: 1.25rem; }}
        .savings {{ background: #c6f6d5; color: #22543d; padding: 10px 20px; border-radius: 20px; display: inline-block; margin-bottom: 20px; }}

        .testimonials {{ padding: 60px 20px; }}
        .testimonial {{ max-width: 600px; margin: 0 auto; text-align: center; font-style: italic; }}
        .testimonial cite {{ display: block; margin-top: 15px; font-style: normal; font-weight: bold; }}

        .cta-section {{ background: #1a365d; color: white; padding: 60px 20px; text-align: center; }}
        .cta-section h2 {{ margin-bottom: 20px; }}
        .cta-section .btn {{ display: inline-block; margin: 10px; }}

        footer {{ background: #2d3748; color: white; padding: 40px 20px; text-align: center; }}
        footer a {{ color: #90cdf4; }}
    </style>
</head>
<body>
    <div class="promo-banner">
        🎉 Exclusive for Frum Lawyers Group: <code>FRUMLAWYERS</code> for 40% OFF all products!
    </div>

    <div class="hero">
        <h1>AI-Powered Tools for Solo Practitioners</h1>
        <p>Automate your practice. Save 10+ hours per week. Focus on what matters - your clients.</p>
        <a href="#products" class="btn btn-primary" style="background: #f6e05e; color: #744210;">Start Free Trial</a>
    </div>

    <div class="container" id="products">
        <h2 style="text-align: center; font-size: 2rem; margin-bottom: 10px;">Our Products</h2>
        <p style="text-align: center; color: #666;">Everything you need to run a modern law practice</p>

        <div class="products-grid">
            {products_html}
        </div>
    </div>

    <div class="bundle-section">
        <h2>Save More with Bundles</h2>
        <div class="bundle-card">
            <div class="savings">Save 46% + 40% group discount!</div>
            <h3>Full Suite Bundle</h3>
            <p>All 6 products - complete practice automation</p>
            <div class="bundle-price">
                <span class="original">$924/mo</span><br>
                <strong>$299/mo</strong>
            </div>
            <p style="margin-bottom: 20px;">With FRUMLAWYERS code: <strong>$179/mo</strong></p>
            <a href="/bundle/full" class="btn btn-primary" style="display: block;">Get Full Suite</a>
        </div>
    </div>

    <div class="testimonials">
        <h2 style="text-align: center; margin-bottom: 40px;">What Attorneys Are Saying</h2>
        <div class="testimonial">
            <p>"LegalDraft AI saves me at least 2 hours every day. The motion templates are exactly what I need for my practice."</p>
            <cite>— Solo Practitioner, Brooklyn, NY</cite>
        </div>
    </div>

    <div class="cta-section">
        <h2>Ready to Automate Your Practice?</h2>
        <p>14-day free trial. No credit card required.</p>
        <a href="/signup" class="btn btn-primary" style="background: #f6e05e; color: #744210;">Start Free Trial</a>
        <a href="/demo/request" class="btn btn-secondary">Schedule Demo</a>
    </div>

    <footer>
        <p>LegalTech Hub - AI Tools for Solo Practitioners</p>
        <p><a href="/contact">Contact</a> | <a href="/privacy">Privacy</a> | <a href="/terms">Terms</a></p>
        <p style="margin-top: 20px; opacity: 0.7;">Built for attorneys, by people who understand your practice.</p>
    </footer>
</body>
</html>
    """
    return HTMLResponse(content=html)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
