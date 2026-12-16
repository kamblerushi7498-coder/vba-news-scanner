# VBA News, Social Media & e-Paper Scanner (Free GitHub Actions)

हा प्रोजेक्ट **मोफत Public GitHub Repository** वर २४ तास (तुमचा PC बंद असतानाही) चालतो.
**वंचित बहुजन आघाडी**, **प्रकाश आंबेडकर**, **सुजात आंबेडकर**, आणि **अंजली आंबेडकर** यांच्याशी संबंधित सर्व बातम्या, YouTube व्हिडिओ, सोशल मीडिया पोस्ट्स आणि e-Paper मधील पाने ऑटोमॅटिक स्कॅन करून तुमच्या Telegram ग्रुपवर पाठवतो.

---

## सेटअप कसा करायचा? (Step-by-Step)

### पायरी १: Telegram Bot आणि Group तयार करा
1. Telegram वर `@BotFather` ला `/newbot` मेसेज पाठवून नवीन बॉट बनवा आणि **Bot Token** कॉपी करा.
2. तुमच्या Telegram Group मध्ये हा बॉट Add करून त्याला **Admin** बनवा.
3. ग्रुपचा **Chat ID** मिळवा (उदा. `-1001234567890`).

### पायरी २: Public GitHub Repository तयार करा
1. GitHub वर नवीन **Public** Repository बनवा (उदा. `vba-news-scanner`) — Public Repo मध्ये GitHub Actions मिनिटे **Unlimited मोफत** असतात.
2. या फोल्डरमधील सर्व फाईल्स त्या Repository मध्ये अपलोड करा.
3. Repository मध्ये **Settings → Actions → General → Workflow permissions** मध्ये जाऊन **Read and write permissions** निवडा आणि Save करा.

### पायरी ३: GitHub Secrets जोडा (सुरक्षिततेसाठी)
Repository च्या **Settings → Secrets and variables → Actions → New repository secret** मध्ये जाऊन खालील Secrets टाका:

#### अनिवार्य (Required):
- `TELEGRAM_BOT_TOKEN` — तुमचा Bot Token
- `TELEGRAM_CHAT_ID` — तुमच्या ग्रुपचा Chat ID (उदा. `-100...`)

#### पर्यायी (Optional — अधिक प्लॅटफॉर्म्ससाठी):
- `EXTRA_RSS_FEEDS` — Google Alerts RSS लिंक्स आणि RSS.app (X, Facebook, Instagram) च्या लिंक्स, स्वल्पविराम (`,`) देऊन जोडा.
- `YOUTUBE_API_KEY` — Google Cloud मधून मोफत YouTube Data API v3 Key (संपूर्ण YouTube सर्चसाठी).
- `APIFY_TOKEN` आणि `APIFY_TASK_IDS` — जर X / Facebook / Instagram साठी Apify वापरत असाल तर.

#### e-Paper PDF OCR व Telegram चॅनेल्ससाठी (Optional):
1. [my.telegram.org](https://my.telegram.org) वर जाऊन **API development tools** मधून `TG_API_ID` आणि `TG_API_HASH` मिळवा.
2. तुमच्या PC वर एकदाच `pip install telethon` करून `python generate_session.py` चालवा — त्यातून `TG_SESSION_STRING` मिळेल.
3. GitHub Secrets मध्ये टाका:
   - `TG_API_ID`
   - `TG_API_HASH`
   - `TG_SESSION_STRING`
   - `TG_SOURCE_CHANNELS` — ज्या पब्लिक e-Paper/News चॅनेल्समधून PDF स्कॅन करायच्या आहेत त्यांची नावे (उदा. `channel1,channel2`).

### पायरी ४: सुरुवात आणि टेस्टिंग
1. GitHub वर **Actions** टॅबमध्ये जा.
2. **News, YouTube & Social Media Scanner** वर क्लिक करून **Run workflow** दाबा.
3. काही सेकंदांत तुमच्या Telegram ग्रुपवर ताज्या बातम्या आणि YouTube लिंक्स येणे सुरू होईल!
