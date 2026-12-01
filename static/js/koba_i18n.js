/**
 * ==============================================================================
 * KobaFlow Universal Bilingual Translation Engine (Kiswahili ⇄ English)
 * ==============================================================================
 * Complete, lossless, real-time client & DOM translation engine.
 * Covers:
 * - All Actors: Chairperson/Admin, Treasurer, Secretary, Regular Member
 * - All Pages: Dashboard, Loans, Treasury, Ledgers, Members, Reports, Portals,
 *              Risk, Settings, About, Rules, Support, Database Console
 * - Headings, Subtitles, Breadcrumbs, Sidebars, Top Navbars, KPI Cards, Tables,
 *   Forms, Buttons, Modals, Placeholders, Tooltips & Badges
 * ==============================================================================
 */

(function(window, document) {
    'use strict';

    // Comprehensive Dictionary: Swahili -> English (All Pages, Actors & Components)
    const DICTIONARY = {
        // ==================== 1. DESKS, ACTORS & ROLES ====================
        "Dawati la Mwenyekiti": "Chairperson Desk",
        "Dawati la Mweka Hazina": "Treasurer Desk",
        "Dawati la Hazina": "Treasury Desk",
        "Dawati la Hazina na Fedha": "Treasury & Finance Desk",
        "Dawati la Katibu": "Secretary Desk",
        "Dawati la Katibu wa Kikundi": "Group Secretary Desk",
        "Dawati la Katibu wa VICOBA": "VICOBA Secretary Desk",
        "Dawati la Mwanachama": "Member Desk",
        "Akaunti Yangu Binafsi": "My Personal Account",
        "Akaunti Yangu": "My Account",
        "Akaunti ya Mwanachama": "Member Account",
        "Akaunti za kuingia (Logins)": "Login Accounts (Logins)",
        "Mwenyekiti": "Chairperson",
        "Mweka Hazina": "Treasurer",
        "Katibu": "Secretary",
        "Mwanachama": "Member",
        "Mwanachama wa Kawaida": "Regular Member",
        "Mwanachama Mkopaji": "Borrower Member",
        "Mwanachama Hai": "Active Member",
        "Wanachama": "Members",
        "Wanachama (Members)": "Members",
        "Wanachama Wote": "All Members",
        "Wanachama Hai": "Active Members",
        "Wanachama Wapya": "New Members",
        "Wanachama Waliosajiliwa": "Registered Members",
        "Wanachama Waliositishwa": "Suspended Members",
        "Viongozi / Staff": "Leaders / Staff",
        "Viongozi Wakuu wa Kikundi": "Executive Group Leadership",
        "Staff (Kiongozi)": "Staff (Executive)",
        "System Admin": "System Admin",
        "Super Admin": "Super Admin",
        "Superuser": "Superuser",
        "Msimamizi Mkuu": "Super Administrator",
        "Msimamizi Mkuu (Superuser)": "Superuser (Administrator)",
        "Mgeni": "Guest",
        "Mgeni (Guest)": "Guest",
        "Mkopaji": "Borrower",
        "Mwenyekiti, Hazina, Katibu": "Chairperson, Treasurer, Secretary",
        "👑 Mwenyekiti": "👑 Chairperson",
        "👑 Mwenyekiti (Chairperson / Admin) • [Protected]": "👑 Chairperson (Chairperson / Admin) • [Protected]",
        "👤 Mwanachama": "👤 Member",
        "👤 Mwanachama wa Kawaida (Regular Member)": "👤 Regular Member",
        "💼 Mweka Hazina": "💼 Treasurer",
        "💼 Mweka Hazina (Treasurer)": "💼 Treasurer",
        "📋 Katibu": "📋 Secretary",
        "📋 Katibu (Secretary)": "📋 Secretary",
        "Chagua Jukumu Lako (Actor / Role):": "Select Your Role (Actor / Role):",
        "Jukumu (Role)": "Role",
        "Jukumu (Role) *": "Role *",
        "Uamuzi wa Katibu": "Secretary Decision",
        "Yanahitaji ukaguzi wa Katibu": "Requires Secretary review",
        "Uidhinishaji wa Mikopo & Daftari la Wanachama": "Loan Approvals & Member Directory",
        "Kituo Kikuu cha Mweka Hazina": "Treasurer Main Control Center",
        "Kituo cha Katibu na Uendeshaji": "Secretary Operations Center",

        // ==================== 2. MAIN NAVIGATION & MODULES ====================
        "Muhtasari Mkuu": "Overview Dashboard",
        "Muhtasari Mkuu (Financial Intelligence)": "Overview Dashboard (Financial Intelligence)",
        "Muhtasari wa Fedha & Takwimu": "Financial Overview & Statistics",
        "VICOBA & SACCOS Intelligence": "VICOBA & SACCOS Intelligence",
        "VICOBA & SACCOS 2.0": "VICOBA & SACCOS 2.0",
        "Idhini ya Mikopo": "Loan Approvals",
        "Idhini ya Mikopo (Loan Applications)": "Loan Approvals (Loan Applications)",
        "Idhini ya Maombi ya Mikopo": "Loan Applications Approval",
        "Usimamizi wa Fedha": "Treasury Management",
        "Usimamizi wa Fedha & Stakabadhi": "Treasury Management & Vouchers",
        "Daftari la Wanachama": "Members Directory",
        "Daftari Kamili la Wanachama": "Complete Members Directory",
        "Daftari Kuu la Wanachama Wote": "Master Directory of All Members",
        "Daftari Kuu la Wanachama": "Master Members Directory",
        "Daftari kamili la VICOBA": "Complete VICOBA Register",
        "Data Science Risk": "Data Science Risk",
        "Data Science Engine": "Data Science Engine",
        "Data Science Credit Score": "Data Science Credit Score",
        "Tathmini ya Hatari (Risk Scoring)": "Risk Assessment (Risk Scoring)",
        "Tathmini ya Data Science ya Alama za Mikopo (Credit Score)": "Data Science Credit Score Assessment",
        "Ripoti Kuu ya Mfumo": "Master System Report",
        "Ripoti Kuu": "Master Report",
        "Ripoti ya Fedha": "Financial Report",
        "Ripoti ya Wanachama": "Members Report",
        "RIPOTI RASMI": "OFFICIAL REPORT",
        "Muhtasari Kamili wa Wanachama, Hisa na Madeni": "Comprehensive Summary of Members, Shares and Loans",
        "Utawala wa Mfumo": "System Administration",
        "Utawala wa Mfumo (Admin)": "System Administration (Admin)",
        "Hifadhidata (Django Console)": "Database (Django Console)",
        "Hifadhidata ya Mfumo": "System Database",
        "Hifadhidata ya Mfumo (Django Admin Console)": "System Database (Django Admin Console)",
        "Utawala wa Hifadhidata (Django Console)": "Database Administration (Django Console)",
        "Utawala na Uendeshaji (Administration)": "Administration & Operations",
        "Mipangilio ya Wasifu": "Profile Settings",
        "Mipangilio ya Wasifu & Mfumo": "Profile & System Settings",
        "Mipangilio ya Wasifu na Mfumo": "Profile and System Settings",
        "Mipangilio ya Akaunti": "Account Settings",
        "Mipangilio ya Akaunti (Profile & System Settings)": "Account Settings (Profile & System)",
        "Mipangilio": "Settings",
        "Urambazaji Mkuu": "Main Navigation",
        "Taarifa & Msaada": "Info & Support",
        "Taarifa na Msaada": "Info & Support",
        "Kuhusu Sisi": "About Us",
        "Kuhusu Sisi (About)": "About Us",
        "Kuhusu KobaFlow VICOBA & SACCOS": "About KobaFlow VICOBA & SACCOS",
        "Kanuni za VICOBA": "VICOBA Rules",
        "Kanuni na Sheria": "Rules & Bye-laws",
        "Kanuni na Sheria Ndogondogo za VICOBA": "VICOBA Constitution & Bye-laws",
        "Kanuni na Sheria za VICOBA": "VICOBA Rules and Regulations",
        "Msaada & Mawasiliano": "Support & Contact",
        "Msaada na Mawasiliano": "Support & Contact",
        "Kituo cha Msaada na Huduma kwa Wateja": "Help Center & Customer Support",
        "Kituo cha Msaada na Mawasiliano": "Help Center & Contact",
        "Toka Kwenye Akaunti": "Sign Out",
        "Toka Kwenye Mfumo": "Log Out of System",
        "Ingia (Login)": "Sign In (Login)",
        "Ingia": "Sign In",
        "Log In": "Sign In",
        "Sign Up": "Sign Up",
        "Unda Akaunti": "Create Account",
        "Create an Account": "Create an Account",
        "Forgot Password?": "Forgot Password?",

        // ==================== 3. LEDGERS & PORTALS ====================
        "Daftari la Hisa": "Shares Ledger",
        "Daftari Kuu la Hisa (Shares Ledger)": "Main Shares Ledger (Shares Ledger)",
        "Leja ya Mtaji wa Hisa": "Share Capital Ledger",
        "Leja kamili ya mtaji wa hisa": "Complete share capital ledger",
        "Akiba za Wanachama": "Members Savings",
        "Daftari Kuu la Akiba (Savings Ledger)": "Main Savings Ledger (Savings Ledger)",
        "Leja ya Amana na Akiba": "Savings & Deposits Ledger",
        "Marejesho ya Mikopo": "Loan Repayments",
        "Daftari la Marejesho ya Mikopo": "Loan Repayments Ledger",
        "Leja ya Marejesho ya Mikopo": "Loan Repayments Ledger",
        "Maombi ya Mikopo": "Loan Applications",
        "Maombi ya Mikopo Yanayosubiri Idhini": "Loan Applications Pending Approval",
        "Maombi ya Mikopo Yanayosubiri Uamuzi": "Loan Applications Pending Decision",
        "Maombi ya mikopo yanayohitaji idhini": "Loan applications requiring approval",
        "Maombi ya Mkopo Mpya": "New Loan Application",
        "Maombi Yanayosubiri": "Pending Applications",
        "Maombi, idhini na mikopo inayodaiwa": "Applications, approvals, and active loans",
        "Mikopo Inayoendelea Kurejeshwa (Active Portfolio)": "Loans Under Active Repayment (Active Portfolio)",
        "Inayohitaji ufuatiliaji wa rejesho": "Requires repayment follow-up",
        "Hisa Zangu": "My Shares",
        "Hisa Zangu (Shares)": "My Shares",
        "Taarifa ya Hisa Zangu": "My Shares Statement",
        "Akiba Zangu": "My Savings",
        "Akiba Zangu (Savings)": "My Savings",
        "Akiba Yangu (Savings)": "My Savings (Savings)",
        "Taarifa ya Akiba Zangu": "My Savings Statement",
        "Mikopo Yangu": "My Loans",
        "Mikopo na Madeni Yangu": "My Loans and Debts",
        "Udhamini Wangu": "My Guarantees",
        "Dhamana Zangu za Mikopo": "My Loan Guarantees",
        "Mikopo Niliyoidhamini (Wadhamini)": "Loans I Guaranteed (Guarantor)",
        "Orodha ya Mikopo Uliyoidhamini": "List of Loans You Guaranteed",
        "Idadi ya Mikopo Uliyoidhamini": "Number of Loans You Guaranteed",
        "Jumla ya Thamani Iliyodhaminiwa": "Total Guaranteed Value",
        "Dhamana hai kwa wanachama": "Active guarantees for members",
        "Hujamdhamini mwanachama yeyote kwa sasa.": "You have not guaranteed any member currently.",
        "Hakuna mikopo hai kwa sasa.": "No active loans currently.",
        "Hakuna akiba zilizorekodiwa bado.": "No savings recorded yet.",
        "Hakuna miamala ya akiba iliyorekodiwa bado.": "No savings transactions recorded yet.",
        "Hakuna hisa zilizorekodiwa bado.": "No shares recorded yet.",
        "Bado hujaweka amana yoyote ya akiba.": "You have not deposited any savings yet.",
        "Hakuna kumbukumbu za hisa bado.": "No share records yet.",
        "Hakuna marejesho bado.": "No repayments recorded yet.",
        "Hakuna maombi ya mikopo yanayosubiri idhini kwa sasa.": "No loan applications pending approval right now.",
        "Hakuna wanachama waliosajiliwa bado.": "No registered members yet.",
        "Hakuna mwanachama aliyepatikana.": "No member found.",
        "Hakuna rekodi zilizopatikana.": "No records found.",
        "Hakuna Deni": "No Outstanding Debt",
        "Hana Deni": "No Debt",
        "Hakuna wadhamini": "No guarantors",
        "Hakuna Kanuni Zilizopatikana": "No Rules Found",
        "Hakuna maswali ya mara kwa mara yaliyowekwa bado.": "No FAQs added yet.",
        "Hakuna michango ya mfuko wa jamii bado.": "No social welfare contributions yet.",
        "Hakuna Majedwali Yaliyopatikana": "No Database Tables Found",
        "Hakuna majedwali yaliyopatikana.": "No tables found.",

        // ==================== 4. FINANCIAL TERMS & METRICS ====================
        "Jumla ya Akiba": "Total Savings",
        "Jumla ya Akiba za Wanachama": "Total Members Savings",
        "Jumla ya Akiba Zangu": "My Total Savings",
        "Akiba Zilizopo": "Available Savings",
        "AKIBA ZILIZOPO": "AVAILABLE SAVINGS",
        "Akiba & Hisa": "Savings & Shares",
        "Akiba binafsi": "Personal Savings",
        "Akiba ya Hiari": "Voluntary Savings",
        "Akiba ya Lazima": "Compulsory Savings",
        "Akiba ya Lazima (Kila Mwezi)": "Compulsory Savings (Monthly)",
        "Akiba ya Lazima na ya Hiari": "Compulsory & Voluntary Savings",
        "Akiba ya Lazima na za hiari": "Compulsory and voluntary savings",
        "Akiba ya Lazima ya Kila Mwezi:": "Monthly Compulsory Savings:",
        "Akiba za lazima na hiari": "Compulsory and voluntary savings",
        "Akiba za lazima na za hiari": "Compulsory and voluntary savings",
        "Amana za Akiba (Deposits)": "Savings Deposits",
        "Jumla ya Hisa": "Total Shares",
        "Jumla ya Mtaji wa Hisa": "Total Share Capital",
        "Mtaji wa Hisa": "Share Capital",
        "MTANJI WA HISA": "SHARE CAPITAL",
        "Mtaji mkuu wa wanachama": "Members core capital",
        "Thamani ya Hisa": "Share Value",
        "Thamani ya Hisa (TZS)": "Share Value (TZS)",
        "Thamani ya Hisa Zangu": "Value of My Shares",
        "Thamani Kamili (TZS)": "Full Value (TZS)",
        "Hisa (Shares)": "Shares",
        "Hisa Zote": "Total Shares",
        "Idadi ya Hisa": "Number of Shares",
        "Idadi ya Hisa *": "Number of Shares *",
        "Idadi ya Hisa Zote": "Total Shares Count",
        "Bei ya Kila Hisa": "Price per Share",
        "Bei ya Kila Hisa (TZS)": "Price per Share (TZS)",
        "Bei ya Kila Hisa (TZS) *": "Price per Share (TZS) *",
        "Bei ya Hisa Moja (Unit Price):": "Unit Price per Share:",
        "Hisa 1 (TZS 10,000)": "1 Share (TZS 10,000)",
        "(TZS 10,000 kila hisa)": "(TZS 10,000 per share)",
        "@ TZS 10,000 kila hisa": "@ TZS 10,000 per share",
        "TZS 10,000 / Hisa": "TZS 10,000 / Share",
        "TZS 20,000 / Mwezi": "TZS 20,000 / Month",
        "TZS 5,000 / Mwezi": "TZS 5,000 / Month",
        "Hisa za Mwanzo (Idadi)": "Initial Shares (Count)",
        "Historia ya Ununuzi wa Hisa": "Shares Purchase History",
        "Ununuzi wa Hisa & Akiba": "Shares Purchase & Savings",
        "Ununuzi wa Hisa (Shares)": "Shares Purchase",
        "Ununuzi wa Hisa": "Shares Purchase",
        "Ununuzi wa Hisa wa Hivi Karibuni": "Recent Shares Purchases",
        "Miamala ya Ununuzi wa Hisa": "Shares Purchase Transactions",
        "Salio la Mkopo": "Loan Balance",
        "Mkopo Ulioidhinishwa": "Approved Loan",
        "DENI LILILOPO": "OUTSTANDING LOAN",
        "Deni Lililopo": "Outstanding Loan",
        "Deni Lililopo (TZS)": "Outstanding Loan (TZS)",
        "Salio Lililobaki": "Remaining Balance",
        "Kiasi cha Awali": "Initial Amount",
        "Kiasi cha Mkopo": "Loan Amount",
        "Kiasi Kilicholipwa": "Amount Paid",
        "Kiasi Kilicholipwa (TZS)": "Amount Paid (TZS)",
        "Kiasi Kilichoombwa": "Requested Amount",
        "Kiasi Kinachoombwa": "Requested Amount",
        "Kiasi Kilichowekwa (TZS)": "Deposited Amount (TZS)",
        "Kiasi Kinacholipwa (TZS) *": "Amount Being Paid (TZS) *",
        "Kiasi Kinachorejeshwa (TZS)": "Repayment Amount (TZS)",
        "Kiasi Ulichodhamini (TZS)": "Amount You Guaranteed (TZS)",
        "Kiasi Unachoomba (TZS)": "Amount You Request (TZS)",
        "Kiasi Unachoomba (TZS) *": "Amount You Request (TZS) *",
        "Kiasi cha Akiba (TZS)": "Savings Amount (TZS)",
        "Kiasi cha Akiba (TZS) *": "Savings Amount (TZS) *",
        "Kikomo cha Juu cha Mkopo:": "Maximum Loan Limit:",
        "Kikomo cha kukopa:": "Borrowing Limit:",
        "Kikomo cha kukopa": "Borrowing Limit",
        "• Kikomo cha kukopa:": "• Borrowing Limit:",
        "KIKOMO CHAKO CHA KUKOPA (MAX CAPACITY)": "YOUR MAXIMUM BORROWING CAPACITY",
        "Uwezo Wako wa Kukopa (Max Capacity)": "Your Borrowing Capacity (Max Capacity)",
        "Kiwango cha Kukopa (Hadi 3x):": "Borrowing Ratio (Up to 3x):",
        "Hadi Mara 3 ya Hisa": "Up to 3x of Shares",
        "Mara 3 ya Thamani ya Hisa (3x Shares)": "3x of Share Value (3x Shares)",
        "Mara 3 ya thamani ya hisa zako": "3x of your share value",
        "Kiwango cha Riba (Interest Rate):": "Interest Rate:",
        "10% Flat Rate": "10% Flat Rate",
        "10.0% Flat Rate": "10.0% Flat Rate",
        "Muda wa Mkopo (Miezi)": "Loan Duration (Months)",
        "Muda wa Mkopo (Miezi) *": "Loan Duration (Months) *",
        "Muda wa Marejesho (Maksimumu):": "Maximum Repayment Period:",
        "Mwezi 1 (Riba 10%)": "1 Month (10% Interest)",
        "Miezi 2 (Riba 10%)": "2 Months (10% Interest)",
        "Miezi 3 (Riba 10%)": "3 Months (10% Interest)",
        "Miezi 6": "6 Months",
        "Miezi 6 (Riba 10%)": "6 Months (10% Interest)",
        "5% kwa kila mwezi wa ziada": "5% per additional month",
        "Adhabu ya Kuchelewa:": "Late Penalty:",
        "Jumla ya Marejesho": "Total Repayments",
        "Jumla ya Marejesho Yaliyokusanywa": "Total Collected Repayments",
        "Marejesho (Repayments)": "Repayments",
        "Marejesho Yaliyopokelewa": "Received Repayments",
        "Marejesho ya mikopo yote": "All loan repayments",
        "Fedha zilizorudi kwenye mzunguko": "Funds returned to circulation",
        "Kumbukumbu zote za malipo ya madeni": "All loan repayment records",
        "Mikopo (Loans)": "Loans",
        "Mikopo & Wadhamini": "Loans & Guarantors",
        "Mikopo hai iliyotolewa": "Active disbursed loans",
        "Mikopo Iliyotolewa (Hai)": "Disbursed Loans (Active)",
        "Mikopo Inayoendelea Kudaiwa": "Loans Under Active Repayment",
        "Mikopo Inayolipwa": "Loans Being Repaid",
        "Mikopo inayorejeshwa": "Loans in repayment",
        "Mikopo na Riba": "Loans and Interest",
        "Mikopo Iliyokamilika Kulipwa:": "Fully Paid Off Loans:",
        "Mikopo Iliyoshindikana (Defaults):": "Defaulted Loans:",
        "Madeni Yaliyopo": "Outstanding Loans",
        "Mkopo Amilifu": "Active Loan",
        "Mkopo Wangu Amilifu": "My Active Loan",
        "Mkopo / Mwanachama": "Loan / Member",
        "Mwanachama & Mkopo": "Member & Loan",
        "Gawio la Faida": "Profit Dividend",
        "Gawio la Haki": "Fair Dividend",
        "Gawio la Mwaka kwa Mbofyo Mmoja": "Annual Dividend in One Click",
        "Makadirio ya Gawio (10%)": "Estimated Dividend (10%)",
        "Muda wa Kugawa Faida (Gawio):": "Dividend Distribution Schedule:",
        "Kila Mwisho wa Mwaka (Desemba)": "Every End of Year (December)",
        "Mwisho wa mwaka wa fedha": "End of financial year",
        "Mfuko wa Jamii": "Social Welfare Fund",
        "Mfuko wa Jamii (Welfare)": "Social Welfare Fund",
        "Mfuko wa Jamii (Jamii Fund)": "Social Welfare Fund",
        "Mfuko wa Jamii & PAR": "Social Welfare Fund & PAR",
        "Mchango wa Mfuko wa Jamii (Welfare):": "Social Welfare Contribution:",
        "Mchango wa dharura & jamii": "Emergency & social contribution",
        "Michango ya dharura na misaada": "Emergency contributions & relief",
        "Mfuko wa dharura za wanachama": "Members emergency fund",
        "Miamala Iliyorekodiwa": "Recorded Transactions",
        "Miamala na rekodi zote": "All transactions and records",
        "Miamala ya amana iliyopo kwenye leja": "Deposit transactions in ledger",
        "Taarifa": "Statement / Details",

        // ==================== 5. GUARANTORS & VERIFICATION ====================
        "Wadhamini": "Guarantors",
        "Wadhamini & Thamani Zao": "Guarantors & Their Equity",
        "Wadhamini 2 kila mkopo": "2 Guarantors per loan",
        "Wadhamini 2 Wenye Hisa": "2 Shareholding Guarantors",
        "Wadhamini wa Mikopo": "Loan Guarantors",
        "Wadhamini Waliochaguliwa": "Selected Guarantors",
        "Mdhamini wa Kwanza": "First Guarantor",
        "Mdhamini wa Kwanza *": "First Guarantor *",
        "Mdhamini wa Pili": "Second Guarantor",
        "Mdhamini wa Pili *": "Second Guarantor *",
        "Mdhmini 1 *": "Guarantor 1 *",
        "Mdhmini 2 *": "Guarantor 2 *",
        "Chagua mdhamini wa kwanza": "Select first guarantor",
        "Chagua mdhamini wa pili": "Select second guarantor",
        "Chagua Wadhamini Wawili (Wadhamini wa Hisa):": "Select Two Guarantors (Share Guarantors):",
        "Kanuni ya VICOBA: Chagua Wadhamini Wawili (Wadhamini wa Hisa):": "VICOBA Rule: Select Two Guarantors (Share Guarantors):",
        "Idadi ya Wadhamini Wanaohitajika:": "Number of Required Guarantors:",
        "Inahitaji Wadhamini 2": "Requires 2 Guarantors",
        "Hakiki wadhamini wawili kisha idhinisha au kataa ombi": "Verify two guarantors then approve or reject request",
        "Hakiki maelezo ya mwombaji na wadhamini kabla ya kutoa au kukataa mkopo.": "Verify applicant and guarantor details before approving or rejecting loan.",
        "Ulinzi wa Wadhamini": "Guarantor Protection",
        "Dhamini na Udhaminiwe Kidijitali": "Guarantee & Be Guaranteed Digitally",

        // ==================== 6. ACTIONS, BUTTONS & FORMS ====================
        "Rudi Nyuma": "Go Back",
        "Rudi Utawala": "Back to Admin",
        "Hifadhi Mabadiliko": "Save Changes",
        "Hifadhi Sasa": "Save Now",
        "Hifadhi Picha Sasa": "Save Photo Now",
        "Hifadhi Akiba": "Save Savings Deposit",
        "Hifadhi Hisa": "Save Shares Purchase",
        "Hifadhi Rejesho": "Save Repayment",
        "Rekodi Akiba ya Mwanachama": "Record Member Savings",
        "Weka Akiba ya Mwanachama": "Deposit Member Savings",
        "Rekodi Rejesho la Mkopo": "Record Loan Repayment",
        "Rekodi Ununuzi wa Hisa": "Record Shares Purchase",
        "Rekodi Hisa": "Record Shares",
        "Rekodi Rejesho": "Record Repayment",
        "Rekodi Akiba": "Record Savings",
        "Rekodi Hisa Mpya": "Record New Shares",
        "Rekodi Rejesho Jipya": "Record New Repayment",
        "Rekodi Akiba Mpya": "Record New Savings",
        "Sajili Mwanachama Mpya": "Register New Member",
        "Sajili Mwanachama": "Register Member",
        "Sajili Sasa": "Register Now",
        "Kamilisha Usajili": "Complete Registration",
        "Omba Mkopo Mpya": "Apply for New Loan",
        "Omba Mkopo": "Apply for Loan",
        "Weka Akiba Mpya": "Deposit New Savings",
        "Weka Akiba": "Deposit Savings",
        "Nunua Hisa Mpya": "Buy New Shares",
        "Nunua Hisa": "Buy Shares",
        "Lipa Marejesho": "Submit Repayment",
        "Ongeza Kanuni Mpya": "Add New Rule",
        "Ongeza Kanuni Mpya (Admin)": "Add New Rule (Admin)",
        "Hariri Kuhusu Sisi (Admin)": "Edit About Us (Admin)",
        "Badilisha Maudhui": "Edit Content",
        "Hariri Kanuni": "Edit Rule",
        "Hariri": "Edit",
        "Futa": "Delete",
        "Tazama": "View",
        "Tazama Zaidi": "View More",
        "Tazama Data": "View Data",
        "Funga": "Close",
        "Funga (Close)": "Close",
        "Thibitisha": "Confirm",
        "Ghairi": "Cancel",
        "Sasisha": "Update",
        "Sasisha Nenosiri": "Update Password",
        "Pakua Ripoti": "Download Report",
        "Chapisha": "Print",
        "Tafuta": "Search",
        "Chuja": "Filter",
        "Onyesha Zote": "Show All",
        "Weka Zote Zimesomwa": "Mark All as Read",
        "Fungua Hapa": "Open Here",
        "Fungua": "Open",
        "Ongeza": "Add",
        "Piga": "Call",
        "Wasilisha Ujumbe": "Submit Message",
        "Wasilisha Maombi ya Mkopo": "Submit Loan Application",
        "Ndio, Ondoa": "Yes, Remove",
        "Ndio, Toka": "Yes, Log Out",
        "Ndio, Thibitisha": "Yes, Confirm",
        "Hapana, Ghairi": "No, Cancel",
        "Pakia Picha Mpya": "Upload New Photo",
        "Ondoa Picha": "Remove Photo",
        "Ondoa Picha?": "Remove Photo?",
        "Badili Hali": "Change Status",
        "Unda Mtumiaji wa Kuingia (Login User)": "Create Login User",
        "Piga Simu Moja kwa Moja": "Call Directly",
        "Excel Export Mara Moja": "Instant Excel Export",
        "Hifadhi Mabadiliko ya Wasifu": "Save Profile Changes",
        "Mfano wa Kitufe": "Button Preview",
        "Hifadhi Rangi za Mfumo": "Save System Colors",

        // ==================== 7. STATUS BADGES ====================
        "Hai": "Active",
        "Hai (Active)": "Active",
        "ACTIVE": "ACTIVE",
        "Hai (Inalipwa)": "Active (In Repayment)",
        "Inarejeshwa": "In Repayment",
        "Inaendelea kurejeshwa": "Repayment in progress",
        "Haitumiki": "Inactive",
        "Hajishughulishi": "Inactive",
        "Imesitishwa": "Suspended",
        "Amesimamishwa": "Suspended",
        "Imezimwa": "Disabled",
        "Inasubiri Idhini": "Pending Approval",
        "Inasubiri": "Pending",
        "Yanasubiri Idhini": "Pending Approval",
        "Imeidhinishwa": "Approved",
        "Anafaa Kukopeshwa": "Eligible for Loan",
        "Imekataliwa": "Rejected",
        "Imekamilika": "Completed",
        "Imemalizika": "Completed / Paid Off",
        "Imefungwa": "Closed",
        "MPYA": "NEW",
        "IMESOMWA": "READ",
        "Hiari": "Optional",
        "Muhimu": "Mandatory",
        "Hatari Ndogo": "Low Risk",
        "Hatari ya Kati": "Medium Risk",
        "Hatari Kubwa": "High Risk",
        "Hatari Kubwa (Zuia)": "High Risk (Hold)",
        "Real-time": "Real-time",
        "2FA Tayari": "2FA Ready",
        "Haijazwa": "Not provided",

        // ==================== 8. FORM FIELDS & TABLE HEADERS ====================
        "-- Chagua Mwanachama --": "-- Select Member --",
        "Chagua Mkopo Unaorejeshwa": "Select Loan Being Repaid",
        "Chagua Mkopo Wenye Deni *": "Select Active Debt Loan *",
        "Mwanachama *": "Member *",
        "Nambari ya Mwanachama": "Member Number",
        "Namba ya Uanachama": "Member Number",
        "Namba ya Uanachama:": "Member Number:",
        "Namba ya Usajili": "Registration Number",
        "Namba": "Number",
        "Namba:": "Number:",
        "Namba & Jina": "Number & Name",
        "Namba & Mwombaji": "Number & Applicant",
        "Namba ya Mkopo": "Loan Number",
        "Namba ya Mkopo / Mwombaji": "Loan Number / Applicant",
        "Jina Kamili": "Full Name",
        "Jina Lako Kamili": "Your Full Name",
        "Jina Kamili la Mwanachama": "Member Full Name",
        "Jina la Mwanachama": "Member Name",
        "Jina la Kwanza": "First Name",
        "Jina la Kwanza *": "First Name *",
        "Jina la Ukoo": "Last Name",
        "Jina la Ukoo *": "Last Name *",
        "Jina la Kati": "Middle Name",
        "Jina la Mwisho": "Last Name",
        "Jina la Mtumiaji": "Username",
        "Jina la Mtumiaji (Username) *": "Username *",
        "Mtumiaji & Jina": "User & Name",
        "Mtumiaji wa Kawaida": "Regular User",
        "Nambari ya Simu": "Phone Number",
        "Namba ya Simu": "Phone Number",
        "Namba ya Simu (+255)": "Phone Number (+255)",
        "Namba ya Simu (+255) *": "Phone Number (+255) *",
        "Namba ya Simu:": "Phone Number:",
        "Simu": "Phone",
        "Simu Kuu ya Msaada": "Main Support Phone",
        "Simu ya Pili / Mbadala": "Alternative Phone",
        "Barua Pepe": "Email Address",
        "Barua Pepe (Email)": "Email Address",
        "Anwani ya Makazi": "Residential Address",
        "Kazi / Biashara": "Occupation / Business",
        "Kazi": "Occupation",
        "Namba ya NIDA": "NIDA ID Number",
        "Namba ya NIDA (Hiari)": "NIDA ID Number (Optional)",
        "Namba ya NIDA:": "NIDA ID Number:",
        "NIDA": "NIDA",
        "Mawasiliano & NIDA": "Contact & NIDA",
        "Taarifa za Mawasiliano & NIDA": "Contact Details & NIDA",
        "Taarifa za mawasiliano, NIDA, na hadhi za uanachama": "Contact information, NIDA, and membership statuses",
        "Jinsia": "Gender",
        "Mme": "Male",
        "Mke": "Female",
        "Tarehe": "Date",
        "Tarehe:": "Date:",
        "Tarehe ya Kujiunga": "Date Joined",
        "Tarehe ya Kujiunga:": "Date Joined:",
        "Tarehe ya Malipo": "Payment Date",
        "Tarehe ya Marejesho": "Repayment Date",
        "Tarehe ya Kuweka": "Deposit Date",
        "Tarehe ya Mchango": "Contribution Date",
        "Tarehe ya Ununuzi": "Purchase Date",
        "Tarehe ya Ombi": "Application Date",
        "Tarehe ya Mwisho": "Due Date",
        "Kiasi": "Amount",
        "Kiasi (TZS)": "Amount (TZS)",
        "Jumla (TZS)": "Total (TZS)",
        "Jumla Uliyolipa (TZS)": "Total You Paid (TZS)",
        "Salio": "Balance",
        "Riba": "Interest",
        "Riba & Muda": "Interest & Duration",
        "Muda & Riba": "Duration & Interest",
        "Muda & Sababu": "Duration & Purpose",
        "Hali": "Status",
        "Hali (Status)": "Status",
        "Hali ya Akaunti": "Account Status",
        "Hali ya Akaunti:": "Account Status:",
        "Hali ya Mkopo": "Loan Status",
        "Hali ya Uanachama:": "Membership Status:",
        "Kitendo": "Action",
        "Vitendo": "Actions",
        "Uamuzi (Actions)": "Decision (Actions)",
        "Vitendo vya Utawala": "Administrative Actions",
        "Vitendo vya CRUD": "CRUD Operations",
        "Maelezo": "Details",
        "Kumbukumbu": "Reference No.",
        "Kodi ya Muamala": "Transaction Reference",
        "Kodi ya Muamala (Reference)": "Transaction Reference",
        "Namba ya Muamala / Reference": "Transaction Reference No.",
        "Njia & Kumbukumbu": "Method & Reference",
        "Njia & Reference": "Method & Reference",
        "Njia ya Malipo": "Payment Method",
        "Njia ya Malipo & Kumbukumbu": "Payment Method & Reference",
        "Taslimu (Cash)": "Cash",
        "Benki (CRDB/NMB)": "Bank (CRDB/NMB)",
        "M-Pesa": "M-Pesa",
        "Tigo Pesa": "Tigo Pesa",
        "Airtel Money": "Airtel Money",
        "Lipa Namba & M-Pesa": "Lipa Namba & M-Pesa",
        "Lipa Namba & QR": "Lipa Number & QR",
        "Aina ya Akiba": "Savings Type",
        "Aina ya Mchango": "Contribution Type",
        "Aina ya Muamala": "Transaction Type",
        "Sababu ya Mkopo / Matumizi": "Loan Purpose / Usage",
        "Sababu ya Mkopo / Matumizi *": "Loan Purpose / Usage *",
        "Lengo la Mkopo (Purpose) *": "Loan Purpose *",
        "Nenosiri": "Password",
        "Nenosiri la Awali": "Current Password",
        "Nenosiri la Awali *": "Current Password *",
        "Nenosiri la Sasa": "Current Password",
        "Nenosiri Jipya": "New Password",
        "Nenosiri Jipya *": "New Password *",
        "Thibitisha Nenosiri": "Confirm Password",
        "Rudia Nenosiri Jipya": "Repeat New Password",
        "Badilisha Nenosiri": "Change Password",
        "Badilisha Nenosiri (Change Password)": "Change Password (Security)",
        "Taarifa za Wasifu (Personal Profile)": "Personal Profile Information",
        "Mpangilio wa Rangi za Mfumo (Color Palette)": "System Color Palette (Appearance)",
        "Wasifu Mfupi (Bio)": "Brief Bio (About You)",
        "Paleti ya Rangi": "Color Palette",
        "Chagua Mandhari ya Rangi": "Choose Color Theme",
        "Chaguo-msingi": "Default",
        "Iliyochaguliwa": "Selected",
        "Kichwa cha Habari": "Heading",
        "Kichwa cha Kanuni": "Rule Title / Heading",
        "Kichwa cha Ujumbe": "Message Subject",
        "Ujumbe": "Message",
        "Ujumbe / Maelezo ya Tatizo": "Message / Problem Details",
        "Kipengele": "Clause / Section",
        "Kipengele / Mada": "Clause / Topic",
        "Maudhui ya Kanuni": "Rule Content",
        "Maelezo Kamili ya Kanuni": "Full Rule Content",
        "Adhabu / Faini": "Penalty / Fine",
        "Faini na Nidhamu": "Fines & Discipline",
        "Swali (Question)": "Question",
        "Jibu Rasmi (Answer)": "Official Answer",
        "Kitengo (Category)": "Category",
        "Tafuta chochote...": "Search anything...",
        "Tafuta chochote…": "Search anything…",
        "Tafuta chochote": "Search anything",
        "Tafuta Chochote": "Search Anything",
        "Tafuta chochote (Ctrl + K au /)": "Search anything (Ctrl + K or /)",
        "Tafuta jina au namba...": "Search name or number...",
        "Tafuta jina au namba…": "Search name or number…",
        "Tafuta sheria au kipengele cha kanuni...": "Search rule or clause...",
        "Tafuta sheria au kipengele cha kanuni…": "Search rule or clause…",
        "Tafuta sheria au kipengele cha kanuni (mfano: mkopo, hisa, faini, gawio)...": "Search rule or clause (e.g. loan, shares, fine, dividend)...",
        "Tafuta kwa jina, simu, au namba ya mwanachama...": "Search by name, phone, or member number...",
        "Tafuta chochote katika mfumo...": "Search anything in the system...",
        "Hakuna matokeo yaliyopatikana": "No matching results found",
        "Arifa na Taarifa za Mfumo": "System Notifications & Alerts",
        "Hakuna arifa mpya kwa sasa": "No new notifications at this time",
        "Badili Mwonekano (Dark/Light)": "Toggle Appearance (Dark/Light)",
        "Badili Mwonekano": "Toggle Appearance",
        "Arifa za Mfumo": "System Notifications",
        "Badili Lugha / Change Language": "Change Language",
        "Badili Lugha": "Change Language",
        "Mipangilio ya Wasifu / Profile Settings": "Profile Settings",
        "Mipangilio ya Wasifu / Settings": "Profile Settings",

        // ==================== 9. DATA SCIENCE & SECURITY ====================
        "Credit Score": "Credit Score",
        "CREDIT SCORE": "CREDIT SCORE",
        "Credit Score (0-100)": "Credit Score (0-100)",
        "Credit Score Yangu": "My Credit Score",
        "Alama 0–100 za Uaminifu": "0–100 Reliability Score",
        "Wastani wa Alama": "Average Score",
        "Daraja la Hatari": "Risk Grade",
        "Kiwango cha Hatari": "Risk Level",
        "Risk Assessment": "Risk Assessment",
        "Hali ya Ulinzi (Security)": "Security Status",
        "Ngazi ya Ulinzi": "Security Level",
        "Ulinzi wa Akaunti:": "Account Security:",
        "CSRF & Role RBAC Imara": "Robust CSRF & Role RBAC",
        "Mamlaka (Permissions)": "Permissions",
        "Kuingia Mwisho": "Last Login",
        "Ukaguzi (Audit)": "Audit",
        "Dhibiti haki za kuingia, kubadilisha manenosiri, na kusitisha uwezo wa mtumiaji.": "Manage login privileges, reset passwords, and suspend user accounts.",
        "Usimamizi wa Akaunti za Kuingia (User Accounts)": "User Accounts Management",
        "Watumiaji wa Mfumo": "System Users",
        "Rekodi za Hifadhidata": "Database Records",
        "Meza za Hifadhidata (Data Tables & Model Health)": "Database Tables (Data Tables & Model Health)",
        "Chumba cha Mitambo ya Chini (System Engine Room)": "System Engine Room",
        "Ripoti ya afya ya hifadhidata ya mfumo na rekodi zilizopo.": "Health report of system database and active records.",
        "Huna idhini ya kutazama majedwali ya hifadhidata kwa akaunti hii.": "You do not have permission to view database tables for this account.",
        "Moduli za Mfumo": "System Modules",
        "Database Engine": "Database Engine",
        "Injini:": "Engine:",
        "Mfumo:": "System:",

        // ==================== AUTHENTICATION & LOGIN ====================
        "Barua Pepe au Namba ya Simu": "Email Address or Phone Number",
        "Barua Pepe au Namba ya Simu ya Akaunti": "Account Email or Phone Number",
        "Weka Barua Pepe au Namba ya Simu": "Enter Email or Phone Number",
        "Nenosiri (Password)": "Password",
        "Verification Code": "Verification Code",
        "Tuma Verification Code": "Send Verification Code",
        "Tuma Kodi Mpya": "Send New Code",
        "Tuma tena baada ya": "Resend in",
        "Badilisha namba au barua pepe": "Change number or email",
        "Badilisha namba/barua pepe": "Change number/email",
        "Ingia kwenye Mfumo": "Log in to System",
        "Ingia kwa Verification Code": "Log in with Verification Code",
        "Umesahau Nenosiri?": "Forgot Password?",
        "Huna akaunti?": "Don't have an account?",
        "Jisajili Hapa (Sign Up)": "Sign Up Here",
        "Ingia kupitia Google": "Sign in with Google",
        "Chagua akaunti ya Google unayotaka kuingia nayo kwenye KobaFlow:": "Choose a Google account to sign in to KobaFlow:",
        "Au ingiza Barua Pepe nyingine ya Google:": "Or enter another Google Email address:",
        "Kodi ya usalama imetumwa kwenye barua pepe:": "Security verification code sent to email:",
        "Mfumo utatuma kodi ya usalama ya tarakimu 6 (Verification Code) moja kwa moja kwenye barua pepe ya akaunti yako.": "The system will send a 6-digit security code (Verification Code) directly to your account email.",
        "au / or": "or",
        "Jisajili kwa Google": "Sign up with Google",
        "Kamilisha Usajili wa Akaunti Yako": "Complete Your Account Registration",
        "Akaunti yako ya Google imethibitishwa. Chagua wadhifa na weka namba yako ya simu kuanza kutumia mfumo:": "Your Google account is verified. Choose your role and enter your phone number to start using the system:",
        "Chagua Wadhifa / Jukumu Lako (Linalotakiwa):": "Choose Your Role / Responsibility (Required):",
        "Kamilisha Usajili na Ingia Kwenye Mfumo": "Complete Registration & Access System",
        "Namba ya Simu (M-Pesa / Tigo Pesa):": "Phone Number (M-Pesa / Tigo Pesa):",
        "Namba ya NIDA (Hiari / Optional):": "NIDA Number (Optional):",
        "Usajili Salama": "Secure Registration",
        "Hutaki kuendelea?": "Don't want to continue?",
        "Rudi Ukurasa wa Kuingia": "Back to Login Page",

        // ==================== 10. LANDING, ABOUT, RULES & CONTENT ====================
        "Jina Rasmi la Kikundi": "Official Group Name",
        "Mwaka wa Kuanzishwa": "Year Established",
        "Eneo la Ofisi / Mikutano": "Office / Meeting Venue",
        "Ofisi & Mikutano": "Office & Meetings",
        "Ofisi Kuu": "Headquarters",
        "WhatsApp ya Kikundi": "Group WhatsApp",
        "Ratiba ya Mikutano ya Kikundi": "Group Meeting Schedule",
        "Mkutano Mkuu": "Annual General Meeting",
        "Masaa ya kazi 2:00 Asb - 11:00 Jioni": "Working Hours 8:00 AM - 5:00 PM",
        "Dhamira Yetu": "Our Mission",
        "Dhima Yetu (Mission)": "Our Mission",
        "Dira Yetu": "Our Vision",
        "Dira Yetu (Vision)": "Our Vision",
        "Thamani Zetu Kuu": "Our Core Values",
        "Historia Fupi ya Kikundi": "Brief Group History",
        "Uongozi wa Kikundi": "Group Leadership",
        "Muundo wa Uongozi": "Governance Structure",
        "Wasiliana Nasi": "Contact Us",
        "Tuma Ujumbe wa Msaada": "Send Support Message",
        "Tuma Ujumbe wa Msaada (Support Ticket)": "Send Support Message (Support Ticket)",
        "Masaa ya Huduma": "Operating Hours",
        "Maswali Yanayoulizwa Mara kwa Mara": "Frequently Asked Questions",
        "Maswali Yanayoulizwa Mara kwa Mara (FAQs)": "Frequently Asked Questions (FAQs)",
        "Maswali na Majibu (FAQ)": "Questions & Answers (FAQ)",
        "Pakua Mwongozo wa VICOBA (PDF)": "Download VICOBA Manual (PDF)",
        "Nambari ya Simu ya Dharura": "Emergency Hotline",
        "Msaada wa Haraka": "Quick Support",
        "Jibu la haraka": "Fast response",
        "Uongozi haujaweka kanuni za kikundi bado.": "Management has not added group rules yet.",
        "Maudhui Kamili ya Kanuni": "Full Rule Content",
        "Hakiki ya Papo Hapo (Live Preview):": "Live Preview:",

        // ==================== 11. COLOR THEMES ====================
        "Cyber Cyan": "Cyber Cyan",
        "Emerald Wealth": "Emerald Wealth",
        "Dhahabu ya SACCOS": "SACCOS Gold",
        "Golden Luxury": "Golden Luxury",
        "Royal Violet": "Royal Violet",
        "Ocean Teal": "Ocean Teal",
        "Sunset Flame": "Sunset Flame",
        "Kijani cha Hazina": "Treasury Green",
        "Machweo & Chungwa": "Sunset & Orange",
        "Samawati & Bahari": "Azure & Ocean",
        "Zambarau & Waridi": "Purple & Pink",
        "Buluu & Indigo (Asili)": "Blue & Indigo (Original)",
        "Rangi Kuu (Primary)": "Primary Color",
        "Rangi ya Pili (Secondary)": "Secondary Color",
        "Rangi Zako Binafsi (Custom Color Pickers):": "Your Custom Colors (Color Pickers):",
        "Paleti ya Rangi ya Mfumo (Personal Palette)": "Personal System Color Palette",
        "Hifadhi Paleti ya Rangi": "Save Color Palette",
        "Hifadhi Taarifa Binafsi": "Save Personal Info",
        "Hifadhi Nenosiri Jipya": "Save New Password",

        // ==================== 12. EXPLANATORY TEXTS & PARAGRAPHS ====================
        "Sasisha picha yako ya wasifu, taarifa za mawasiliano, nenosiri, na mandhari ya rangi ya mfumo (Color Palette)": "Update your profile photo, contact details, password, and system color palette",
        "Fanya miamala yote ya akiba na mikopo kwa usalama kupitia simu yako ya mkononi kutoka popote nchini Tanzania.": "Perform all savings and loan transactions securely via your mobile phone from anywhere in Tanzania.",
        "Gawanya faida na riba ya mwaka kwa uadilifu kamili. Pakua taarifa kamili ya Excel kwa ajili ya Mkutano Mkuu wa Mwaka kwa sekunde.": "Distribute annual profit and interest with total integrity. Download full Excel report for Annual General Meeting in seconds.",
        "Hapa unaweza kuona hisa zako, akiba, alama za uaminifu, na kuomba mkopo mpya.": "Here you can view your shares, savings, reliability score, and apply for a new loan.",
        "Jiunge na mtandao wa kisasa wa kuweka akiba na kukopa. Pata Namba yako ya Uanachama ya kudumu kwa sekunde chache.": "Join our modern savings and loan network. Get your permanent Member Number in seconds.",
        "Kagua maombi ya mikopo, thibitisha wadhamini wa hisa, na dhibiti kumbukumbu za wanachama.": "Review loan applications, verify share guarantors, and manage member records.",
        "Kila hisa inarekodiwa papo hapo pamoja na namba ya muamala ya simu. Kila mwanachama anajua thamani ya mtaji wake kila sekunde.": "Each share is recorded instantly with mobile reference number. Every member knows their capital value in real time.",
        "Kuunganisha wanachama katika mfumo mmoja salama wa kurekodi akiba, hisa, na maendeleo bila madaftari ya karatasi.": "Connecting members in one secure platform to record savings, shares, and progress paperlessly.",
        "Kuza Mtaji wa Kikundi Kidijitali": "Grow Group Capital Digitally",
        "Mfuko wa Jamii unakulinda wewe na familia yako dhidi ya matatizo ya kiafya, misiba, au dharura za ghafla.": "Social Welfare Fund protects you and your family against medical emergencies, bereavement, or sudden crises.",
        "Mfumo wa Data Science unaunda rekodi yako ya kifedha (Alama 0-100) inayokupa hadhi ya kukopa kiasi kikubwa zaidi kwa urahisi.": "The Data Science system builds your credit profile (Score 0-100), enabling you to borrow larger amounts with ease.",
        "Miamala ya akiba za kila mwezi za wanachama wote.": "Monthly savings transactions of all members.",
        "Miamala yote ya marejesho ya mikopo kutoka kwa wanachama.": "All loan repayments from members.",
        "Nunua hisa na weka akiba kila kikao. Kila hisa unayonunua inaongeza nguvu yako ya kukopa na kupokea gawio kubwa mwisho wa mwaka.": "Buy shares and save every session. Each share increases your borrowing capacity and annual dividend.",
        "Orodha kamili ya hisa zote zilizonunuliwa na wanachama.": "Complete list of all shares bought by members.",
        "Rekodi ununuzi wa hisa, akiba za wanachama, na marejesho ya mikopo kwa usahihi wa 100%.": "Record shares purchases, member savings, and loan repayments with 100% precision.",
        "Taarifa kamili ya hisa zote ulizonunua tangu kujiunga na kikundi.": "Complete statement of all shares you purchased since joining the group.",
        "Unaweza kuhakiki taarifa zote hapa chini kisha bofya kitufe cha kulia kupakua faili kamili la Excel.": "You can review all information below then click the right button to download full Excel file.",
        "Unawajibika kwa asilimia ya mkopo endapo mkopaji atashindwa kurejesha.": "You are responsible for the guaranteed loan percentage if the borrower defaults.",
        "Usiwe na hofu ya kupoteza haki zako. Mfumo unahakikisha kila mdhamini anathibitishwa kupitia hisa zake bila usumbufu.": "Have no fear of losing your rights. The system ensures each guarantor is verified via their shares seamlessly.",
        "Wadhamini wanathibitishwa kidijitali kwa thamani ya hisa zao. Salama kwa kikundi na salama kwa mkopaji mwenyewe.": "Guarantors are verified digitally through their share equity. Safe for the group and safe for the borrower.",
        "Weka akiba, nunua hisa, na lipa marejesho ya mikopo yako ukiwa popote nchini Tanzania kupitia huduma za fedha za simu.": "Deposit savings, buy shares, and pay loan repayments from anywhere in Tanzania via mobile financial services.",
        "Algoriti yetu ya Python inachanganua nidhamu ya ulipaji (Alama 0-100) kuzuia madeni sugu kabla hayajatokea.": "Our Python algorithm analyzes repayment discipline (Score 0-100) to prevent non-performing loans before they occur.",
        "Inakokotoa uwezo wa kulipa kwa kutumia takwimu za akiba, hisa, na historia ya marejesho kwa Python/Pandas algorithm.": "Calculates repayment capacity using savings, shares, and repayment history data via Python/Pandas algorithm.",
        "Jaribu kuandika jina tofauti, namba ya simu, au namba ya NIDA/mkopo.": "Try typing a different name, phone number, or NIDA ID/loan number.",
        "Je, una uhakika unataka kumfuta mwanachama huyu?": "Are you sure you want to delete this member?",
        "Jenga Alama Yako ya Credit Score": "Build Your Credit Score",
        "Wekeza Katika Hisa za Kikundi": "Invest in Group Shares",
        "Msaada wa Dharura Wakati wa Shida": "Emergency Support in Times of Need",
        "Mshikamano wa Kweli": "True Solidarity",
        "Hesabu Bila Makosa": "Error-free Accounting",
        "Hesabu Sahihi ya Gawio": "Accurate Dividend Calculation",
        "FinTech ya Simu": "Mobile FinTech",
        "Ufikiaji wa Mikopo": "Loan Accessibility",
        "Uidhinishaji wa Haraka": "Fast Approval",
        "Uthibitisho Papo Hapo": "Instant Confirmation",
        "Utoaji Mikopo Wenye Wadhamini Halisi": "Loan Issuance with Genuine Guarantors",
        "Uwazi kwa Wote": "Transparency for All",
        "Ukuaji wa Mtaji": "Capital Growth",
        "Umoja & Mtaji wa Jamii": "Unity & Social Capital",
        "Usajili wa Haraka": "Quick Registration",
        "Usalama wa Kikundi": "Group Security",
        "Ushauri wa Mfumo": "System Recommendation",
        "Ushirikiano wa M-Pesa & Tigo Pesa": "M-Pesa & Tigo Pesa Collaboration",
        "Unganisha na M-Pesa & Tigo Pesa": "Integrate with M-Pesa & Tigo Pesa",
        "Tanzania Digital Financial Inclusion 🇹🇿": "Tanzania Digital Financial Inclusion 🇹🇿",
        "Core Equity • Msingi wa Gawio": "Core Equity • Dividend Foundation",
        "Core Equity • Mtaji wako": "Core Equity • Your Capital",
        "Hisa na Akiba kwa Uwazi wa 100%": "Shares & Savings with 100% Transparency",
        "Karibu Kwenye VICOBA ya Kidijitali": "Welcome to Digital VICOBA",
        "Hakuna Karatasi": "Paperless",
        "Hakuna Kupotea Madaftari": "No Lost Ledgers",
        "Kinga ya Madeni Sugu": "Default Protection",
        "Risiti za Kidijitali": "Digital Receipts",
        "Utawala Bora": "Good Governance",
        "Inatafuta kwenye mfumo mzima...": "Searching across the entire system...",
        "Inatambua jukumu na mamlaka...": "Identifying role and permissions...",
        "Inathibitisha usalama wa akaunti...": "Verifying account security...",
        "Inafungua dashibodi yako...": "Opening your dashboard..."
    };

    // Precompile Lowercase Lookup Table
    const LOWER_DICTIONARY = {};
    for (const [sw, en] of Object.entries(DICTIONARY)) {
        LOWER_DICTIONARY[sw.trim().toLowerCase()] = en;
    }

    /**
     * Smart Translation matching with support for:
     * - Exact string matches
     * - Lowercase matches
     * - Trailing punctuation (*, :, -, (, ))
     * - Leading icons/bullets (•, 👑, 💼, 📋, 👤, +)
     * - Dynamic numerical and regex patterns
     */
    function smartTranslate(text) {
        if (!text) return null;
        const trimmed = text.trim();
        if (!trimmed) return null;

        // 1. Direct match
        if (DICTIONARY[trimmed]) return DICTIONARY[trimmed];

        // 2. Case-insensitive match
        const lower = trimmed.toLowerCase();
        if (LOWER_DICTIONARY[lower]) return LOWER_DICTIONARY[lower];

        // 3. Leading plus sign: e.g. "+ Rekodi Hisa" -> "+ Record Shares"
        const matchPlus = trimmed.match(/^\+\s*(.+)$/);
        if (matchPlus) {
            const inner = smartTranslate(matchPlus[1]);
            if (inner) return `+ ${inner}`;
        }

        // 4. Trailing punctuation: e.g. "Jina la Kwanza *" -> "First Name *"
        const matchPunct = trimmed.match(/^(.*?)([\s]*[\*\:\-\(\)]+)$/);
        if (matchPunct) {
            const core = matchPunct[1].trim();
            const punct = matchPunct[2];
            if (DICTIONARY[core]) return DICTIONARY[core] + punct;
            if (LOWER_DICTIONARY[core.toLowerCase()]) return LOWER_DICTIONARY[core.toLowerCase()] + punct;
        }

        // 5. Leading icon or bullet: e.g. "• Mwenyekiti" -> "• Chairperson"
        const matchLead = trimmed.match(/^([^\w\s]+[\s]+)(.*)$/);
        if (matchLead) {
            const lead = matchLead[1];
            const core = matchLead[2].trim();
            if (DICTIONARY[core]) return lead + DICTIONARY[core];
            if (LOWER_DICTIONARY[core.toLowerCase()]) return lead + LOWER_DICTIONARY[core.toLowerCase()];
        }

        // 5b. Bullet segment translation: e.g. "• Kikomo cha kukopa: TZS 0"
        if (trimmed.startsWith('•')) {
            const afterBullet = trimmed.substring(1).trim();
            const translatedCore = smartTranslate(afterBullet);
            if (translatedCore) {
                return `• ${translatedCore}`;
            }
        }

        // 6. Dynamic Regex Patterns
        // Pattern: "Karibu, <Name>" -> "Welcome, <Name>"
        const matchKaribu = trimmed.match(/^Karibu,\s*(.+)$/i);
        if (matchKaribu) {
            return `Welcome, ${matchKaribu[1]}`;
        }

        // Pattern: "<X> Wanachama Hai" -> "<X> Active Members"
        const matchWanachamaHai = trimmed.match(/^(\d+)\s+Wanachama\s+Hai$/i);
        if (matchWanachamaHai) {
            return `${matchWanachamaHai[1]} Active Members`;
        }

        // Pattern: "<X> Hisa" -> "<X> Shares"
        const matchHisaCount = trimmed.match(/^(\d+)\s+Hisa$/i);
        if (matchHisaCount) {
            return `${matchHisaCount[1]} Shares`;
        }

        // Pattern: "<X> maombi" -> "<X> applications"
        const matchMaombi = trimmed.match(/^(\d+)\s+maombi$/i);
        if (matchMaombi) {
            return `${matchMaombi[1]} applications`;
        }

        // Pattern: "Jumla ya wanachama waliosajiliwa kwenye VICOBA: <X>" -> "Total members registered in VICOBA: <X>"
        const matchJumlaWana = trimmed.match(/^Jumla ya wanachama waliosajiliwa kwenye VICOBA:\s*(\d+)$/i);
        if (matchJumlaWana) {
            return `Total members registered in VICOBA: ${matchJumlaWana[1]}`;
        }

        // Pattern: "Kikomo cha kukopa: <X>" -> "Borrowing limit: <X>"
        const matchKikomo = trimmed.match(/^Kikomo cha kukopa:\s*(.+)$/i);
        if (matchKikomo) {
            return `Borrowing limit: ${matchKikomo[1]}`;
        }

        // Pattern: "<X> Hisa • Kikomo cha kukopa: <Y>" -> "<X> Shares • Borrowing limit: <Y>"
        const matchHisaKikomo = trimmed.match(/^(\d+)\s*Hisa\s*•\s*Kikomo cha kukopa:\s*(.+)$/i);
        if (matchHisaKikomo) {
            return `${matchHisaKikomo[1]} Shares • Borrowing limit: ${matchHisaKikomo[2]}`;
        }

        // Pattern: "TZS 10,000 kila hisa" -> "TZS 10,000 per share"
        if (/^TZS\s+[\d,]+\s+kila\s+hisa$/i.test(trimmed)) {
            return trimmed.replace(/kila\s+hisa/i, 'per share');
        }

        // Pattern: "TZS ... / Mwezi" -> "TZS ... / Month"
        if (/^TZS\s+[\d,]+\s*\/\s*Mwezi$/i.test(trimmed)) {
            return trimmed.replace(/Mwezi/i, 'Month');
        }

        // Pattern: "Miezi X (Riba Y%)" -> "X Months (Y% Interest)"
        const matchMonths = trimmed.match(/^Miezi\s+(\d+)\s*\(Riba\s+(\d+[\.\d]*%)\)$/i);
        if (matchMonths) {
            return `${matchMonths[1]} Months (${matchMonths[2]} Interest)`;
        }
        const matchMonth = trimmed.match(/^Mwezi\s+(\d+)\s*\(Riba\s+(\d+[\.\d]*%)\)$/i);
        if (matchMonth) {
            return `${matchMonth[1]} Month (${matchMonth[2]} Interest)`;
        }

        // Pattern: "Hisa X (TZS Y)" -> "X Share(s) (TZS Y)"
        const matchShare = trimmed.match(/^Hisa\s+(\d+)\s*\((TZS\s*[\d,]+)\)$/i);
        if (matchShare) {
            return `${matchShare[1]} Share(s) (${matchShare[2]})`;
        }

        return null;
    }

    /**
     * Translates an individual DOM Text Node
     */
    function translateTextNode(node, toLang) {
        if (toLang === 'en') {
            const raw = node.nodeValue;
            if (!raw || !raw.trim()) return;

            // Cache original Swahili text on first touch
            if (node._kobaOrigText === undefined) {
                node._kobaOrigText = raw;
            }

            const translated = smartTranslate(raw);
            if (translated) {
                const leading = raw.match(/^\s*/)[0];
                const trailing = raw.match(/\s*$/)[0];
                node.nodeValue = leading + translated + trailing;
            }
        } else if (toLang === 'sw') {
            // Restore exact original Swahili
            if (node._kobaOrigText !== undefined) {
                node.nodeValue = node._kobaOrigText;
            }
        }
    }

    /**
     * Translates element attributes (placeholder, title, aria-label)
     */
    function translateAttributes(el, toLang) {
        // 1. Placeholder
        if (el.hasAttribute('placeholder')) {
            const ph = el.getAttribute('placeholder');
            if (toLang === 'en') {
                if (!el.hasAttribute('data-koba-orig-ph')) {
                    el.setAttribute('data-koba-orig-ph', ph);
                }
                const trans = smartTranslate(ph);
                if (trans) el.setAttribute('placeholder', trans);
            } else if (toLang === 'sw') {
                if (el.hasAttribute('data-koba-orig-ph')) {
                    el.setAttribute('placeholder', el.getAttribute('data-koba-orig-ph'));
                }
            }
        }

        // 2. Title
        if (el.hasAttribute('title')) {
            const tit = el.getAttribute('title');
            if (toLang === 'en') {
                if (!el.hasAttribute('data-koba-orig-title')) {
                    el.setAttribute('data-koba-orig-title', tit);
                }
                const trans = smartTranslate(tit);
                if (trans) el.setAttribute('title', trans);
            } else if (toLang === 'sw') {
                if (el.hasAttribute('data-koba-orig-title')) {
                    el.setAttribute('title', el.getAttribute('data-koba-orig-title'));
                }
            }
        }
    }

    /**
     * Recursively walks element and translates leaf text nodes & attributes
     */
    function walkAndTranslate(root, toLang) {
        if (!root || root.nodeType !== Node.ELEMENT_NODE) return;

        // Skip non-visible or code tags
        const tagName = root.tagName.toUpperCase();
        if (tagName === 'SCRIPT' || tagName === 'STYLE' || tagName === 'NOSCRIPT' || tagName === 'SVG') {
            return;
        }

        translateAttributes(root, toLang);

        const childNodes = root.childNodes;
        for (let i = 0; i < childNodes.length; i++) {
            const child = childNodes[i];
            if (child.nodeType === Node.TEXT_NODE) {
                translateTextNode(child, toLang);
            } else if (child.nodeType === Node.ELEMENT_NODE) {
                walkAndTranslate(child, toLang);
            }
        }
    }

    // Public Translation API
    const KobaTranslator = {
        currentLang: 'sw',

        init: function() {
            const savedLang = localStorage.getItem('koba_lang') || 'sw';
            this.setLangBadge(savedLang);
            if (savedLang === 'en') {
                this.applyLanguage('en');
            }
            this.observeMutations();
        },

        setLangBadge: function(lang) {
            const labels = document.querySelectorAll('#currentLangLabel');
            labels.forEach(lbl => {
                lbl.textContent = lang.toUpperCase();
            });
        },

        applyLanguage: function(lang) {
            this.currentLang = lang;
            localStorage.setItem('koba_lang', lang);
            this.setLangBadge(lang);
            document.documentElement.lang = lang;

            // Walk entire body
            if (document.body) {
                walkAndTranslate(document.body, lang);
            }
        },

        toggle: function() {
            const targetLang = (this.currentLang === 'sw') ? 'en' : 'sw';
            this.applyLanguage(targetLang);
            return targetLang;
        },

        observeMutations: function() {
            if (!window.MutationObserver || !document.body) return;
            let timeout = null;
            const observer = new MutationObserver(mutations => {
                if (this.currentLang !== 'en') return;
                clearTimeout(timeout);
                timeout = setTimeout(() => {
                    mutations.forEach(mutation => {
                        mutation.addedNodes.forEach(node => {
                            if (node.nodeType === Node.ELEMENT_NODE) {
                                walkAndTranslate(node, 'en');
                            } else if (node.nodeType === Node.TEXT_NODE) {
                                translateTextNode(node, 'en');
                            }
                        });
                    });
                }, 60);
            });

            observer.observe(document.body, {
                childList: true,
                subtree: true
            });
        }
    };

    window.KobaTranslator = KobaTranslator;

    // Auto initialize on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => KobaTranslator.init());
    } else {
        KobaTranslator.init();
    }

})(window, document);
