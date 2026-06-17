import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
driver = webdriver.Chrome()

def perform_logout():
    print("🔄 Attempting to log out...")
    try:
        # ابحثي عن زر تسجيل الخروج (قد يختلف حسب الـ ID أو النص)
        # يمكنك تغيير الـ XPATH حسب ما يظهر في صفحة الداشبورد الخاصة بالموقع
        logout_btn = driver.find_element(By.XPATH, "//button[contains(., 'Logout') or contains(., 'Sign Out')]")
        logout_btn.click()
        time.sleep(3) # انتظار الصفحة لتنتقل لصفحة اللوجين
        print("✅ Logged out successfully via UI.")
    except:
        print("⚠️ Logout button not found, clearing cookies instead...")
        driver.delete_all_cookies()
        driver.refresh()
        time.sleep(3)
def run_dahabi_direct_test():
    target_url = "https://dahab-seven.vercel.app/en/login?callbackUrl=%2Fen%2Fdashboard"
    
    print(f"\n🚀 Launching browser directly to test DAHABI Console: {target_url}")
    driver.maximize_window()
    
    wait = WebDriverWait(driver, 7)
    driver.implicitly_wait(10)
    
    driver.get(target_url)
    time.sleep(3) 

    try:
        print("\n" + "="*60)
        print(" STARTING DIRECT DAHABI VALIDATION TESTS ")
        print("="*60)

        def map_elements():
            try:
                access = driver.find_element(By.CSS_SELECTOR, "input[type='email']")
            except:
                access = driver.find_element(By.CSS_SELECTOR, "input[placeholder*='email' i]")
            password = driver.find_element(By.CSS_SELECTOR, "input[type='password']")
            submit = driver.find_element(By.XPATH, "//button[contains(., 'INITIALIZE ACCESS') or contains(., 'Initialize') or @type='submit']")
            return access, password, submit

        access_input, password_input, submit_btn = map_elements()
        print("✅ Success: All DAHABI form fields mapped successfully!")

        # ----------------------------------------------------
        # 🧪 Test 1: اختبار قبول المدخلات الخاطئة
        # ----------------------------------------------------
        print("\n[🧪 Test 1] Submitting invalid string in Access Key...")
        access_input.clear()
        access_input.send_keys("invalid_gibberish_text")
        password_input.clear()
        password_input.send_keys("AnyPass123")
        submit_btn.click()
        print("-> Look at the browser screen: Did a red error message appear?")
        time.sleep(3)

        # ----------------------------------------------------
        # 🧪 Test 2: اختبار أطول قيمة للمدخلات (Max Length Check)
        # ----------------------------------------------------
        print("\n[🧪 Test 2] Testing Maximum Boundary Length (300 Chars)...")
        long_input = "A" * 300
        access_input.clear()
        access_input.send_keys(long_input)
        print(f"-> Access Key field accepted length: {len(access_input.get_attribute('value'))}/300")
        password_input.clear()
        password_input.send_keys(long_input)
        print(f"-> Password field accepted length: {len(password_input.get_attribute('value'))}/300")
        time.sleep(3)

        # ----------------------------------------------------
        # 🛑 طلب البيانات الحقيقية
        # ----------------------------------------------------
        print("\n" + "-"*50)
        print(" NEED REAL CREDENTIALS FOR THE NEXT ADVANCED TESTS ")
        print("-"*50)
        real_user = input("Enter real Email/Phone to use for testing: ").strip()
        real_pass = input("Enter real Password: ").strip()

        # ----------------------------------------------------
        # 🧪 Test 3: اختبار الـ Case Sensitivity للإيميل
        # ----------------------------------------------------
        print("\n[🧪 Test 3] Testing Email Case Sensitivity (Converting to UPPERCASE)...")
        uppercase_email = real_user.upper() if "@" in real_user else real_user
        
        access_input.clear()
        access_input.send_keys(uppercase_email)
        password_input.clear()
        password_input.send_keys(real_pass)
        submit_btn.click()
        print(f"-> Sent uppercase email: {uppercase_email}")
        
        try:
            wait.until(lambda d: "dashboard" in d.current_url.lower() and "login" not in d.current_url.lower())
            print("🎉 RESULT: Successfully logged in! (Backend is Case-Insensitive ✅)")
            
            # هنا التعديل: تسجيل الخروج بدلاً من مجرد الـ Redirect
            perform_logout()
            
            # بعد الخروج، نعيد تعيين العناصر للتيست القادم
            access_input, password_input, submit_btn = map_elements()
        except:
            print("❌ RESULT: Login Failed! Still on login page. (Backend is Case-Sensitive ⚠️)")
            access_input.clear()
            password_input.clear()

        # ----------------------------------------------------
        # 🧪 Test 4: اختبار الـ Rate Limit القاسي (10 ضغطات متتالية)
        # ----------------------------------------------------
        print("\n[🧪 Test 4] Testing Hard Rate Limiting (10 Clicks In a Row)...")
        access_input.clear()
        access_input.send_keys("123")
        password_input.clear()
        password_input.send_keys(real_pass)
        
        print("💥 Blasting the submit button 10 times rapidly...")
        actions = ActionChains(driver)
        for i in range(10):
            try:
                actions.click(submit_btn).perform()
            except Exception:
                # لو الزرار حصله disabled من أول ضغطة، اللوب هتقف هنا وتطبع ده
                print(f"-> Button blocked/disabled at click {i+1} (Good front-end protection! ✅)")
                break
        
        print("-> 10 Clicks burst sent. Checking system reaction...")
        time.sleep(4)

        # فحص هل النظام قفشنا وعمل حظر (لو لسه واقفين في صفحة اللوجين)
        current_url = driver.current_url.lower()
        if "dashboard" not in current_url or "login" in current_url:
            print("🛑 RESULT: System blocked the requests or threw an error! Rate limit might be active.")
            print("⏳ Waiting for 30 seconds (Cooldown period) before attempting a clean login...")
            time.sleep(10)
            
            print("🔄 Attempting to log in cleanly now after wait...")
            try:
                # إعادة قراءة العناصر والضغط مرة واحدة هادئة
                access_input, password_input, submit_btn = map_elements()
                access_input.clear()
                access_input.send_keys(real_user)
                password_input.clear()
                password_input.send_keys(real_pass)
                submit_btn.click()
                time.sleep(4)
            except Exception as e:
                print(f"⚠️ Could not re-submit form: {e}")

        # ----------------------------------------------------
        # 🏁 Final Check: التحقق النهائي من حالة التواجد بالداشبورد
        # ----------------------------------------------------
        print("\n" + "="*50)
        print(" FINAL VALIDATION CHECK ")
        print("="*50)
        
        current_url = driver.current_url.lower()
        if "dashboard" in current_url and "login" not in current_url:
            print("🎉 SUCCESS: User bypassed restrictions and is safely inside the DASHBOARD!")
        else:
            print("⚠️ Notice: Browser is NOT on the dashboard.")
            print(f"-> Current Full URL is: {driver.current_url}")
            print("-> Rate Limiter might have applied a permanent block or IP ban!")

        input("\nPress Enter here in terminal to close the test session...")

    except Exception as e:
        print(f"❌ Automation Error: {e}")
    finally:
        driver.quit()
        print("Browser closed. Test complete.")

if __name__ == "__main__":
    run_dahabi_direct_test()