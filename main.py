import os
import time
import requests

# قراءة المتغيرات من Secrets قيتهوب
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
TERM = "202610"  # رمز الفصل الدراسي


def send_telegram(msg):
  if not BOT_TOKEN or not CHAT_ID:
    print("الـ Tokens مو مضافة بالـ Secrets!")
    return
  url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
  requests.post(url, data={"chat_id": CHAT_ID, "text": msg})


def check_banner():
  # إنشاء جلسة تلقائية تتعامل مع الكوكيز بنفسها
  s = requests.Session()
  s.headers.update({
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
          " like Gecko) Chrome/151.0.0.0 Safari/537.36"
      ),
      "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
  })

  try:
    # 1. فتح صفحة البحث المبدئية لتوليد الـ Session تلقائياً
    init_url = "https://bannservices.seu.edu.sa/StudentRegistrationSsb/ssb/term/termSelection?mode=search"
    s.get(init_url, timeout=15)

    # 2. تثبيت الفصل الدراسي داخل الجلسة (Search Term)
    post_term_url = "https://bannservices.seu.edu.sa/StudentRegistrationSsb/ssb/term/search?mode=search"
    s.post(
        post_term_url,
        data={"term": TERM, "studyPath": "", "systemId": ""},
        headers={
            "X-Requested-With": "XMLHttpRequest",
            "Referer": init_url,
        },
        timeout=15,
    )

    # 3. إرسال أمر البحث عن الشعب
    search_url = "https://bannservices.seu.edu.sa/StudentRegistrationSsb/ssb/searchResults/searchResults"
    unique_session_id = f"auto_{int(time.time() * 1000)}"

    params = {
        "txt_term": TERM,
        "startDatepicker": "",
        "endDatepicker": "",
        "uniqueSessionId": unique_session_id,
        "pageOffset": "0",
        "pageMaxSize": "10",
        "sortColumn": "subjectDescription",
        "sortDirection": "asc",
    }

    res = s.get(
        search_url,
        params=params,
        headers={
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://bannservices.seu.edu.sa/StudentRegistrationSsb/ssb/classSearch/classSearch",
        },
        timeout=15,
    )

    # 4. معالجة النتيجة
    data = res.json()
    total_count = data.get("totalCount", 0)

    if total_count > 0:
      send_telegram(
          f"🚨 عاااجل! نزلت الشعب في البانر، العدد المتوفر حالياً: {total_count}"
      )
      print(f"🔥 نزلت الشعب! تم إرسال تنبيه بالتيليجرام. (العدد: {total_count})")
    else:
      print("✅ تم الفحص بنجاح: لا توجد شعب حتى الآن (totalCount = 0)")

  except Exception as e:
    print(f"❌ حدث خطأ أثناء الاتصال: {e}")
 

if __name__ == "__main__":
  check_banner()