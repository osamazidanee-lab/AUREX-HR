package com.ozhr.mobile

import android.os.Bundle
import android.os.CountDownTimer
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.core.content.ContextCompat

/** قفل التطبيق: إنشاء كلمة سر أول مرة، ثم إدخالها أو البصمة في كل مرة. 10 محاولات خاطئة تمسح الربط. */
class LockActivity : AppCompatActivity() {
    private lateinit var store: Store
    private lateinit var msg: TextView
    private var timer: CountDownTimer? = null

    override fun onCreate(b: Bundle?) {
        super.onCreate(b); secureWindow(); store = Store(this)
        val setup = !store.hasPin
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(C.BG); layoutDirection = View.LAYOUT_DIRECTION_RTL }
        root.addView(header(if (setup) "إنشاء كلمة سر للتطبيق" else "OZ_HR مقفل", if (setup) "6 أحرف على الأقل. ستُطلب عند كل فتح للتطبيق." else "أدخل كلمة السر أو استخدم البصمة"))
        val pw = input("كلمة السر", password = true)
        val pw2 = input("أعد كتابة كلمة السر", password = true)
        msg = text("", 13f, C.RED).apply { gravity = Gravity.CENTER; setPadding(0, dp(6), 0, dp(6)) }
        root.addView(pw)
        if (setup) root.addView(pw2)
        root.addView(msg)
        root.addView(button(if (setup) "حفظ ومتابعة" else "فتح") {
            val p = pw.text.toString()
            if (setup) {
                when {
                    p.length < 6 -> msg.text = "كلمة السر أقصر من 6 أحرف"
                    p != pw2.text.toString() -> msg.text = "كلمتا السر غير متطابقتين"
                    else -> { store.savePin(p); Session.unlocked = true; offerBiometric() }
                }
            } else tryUnlock(p, pw)
        })
        if (!setup && store.biometric) root.addView(button("فتح بالبصمة", C.WHITE, C.INDIGO) { biometric() })
        setContentView(root)
        if (!setup && store.biometric) biometric()
    }

    private fun tryUnlock(p: String, field: android.widget.EditText) {
        val wait = store.lockedForMs()
        if (wait > 0) { msg.text = "انتظر ${wait / 1000} ثانية قبل المحاولة"; return }
        if (store.checkPin(p)) { store.put("fails", "0"); Session.unlocked = true; finish(); return }
        field.setText("")
        val n = store.failed()
        if (n >= 10) { store.wipe(); Session.unlocked = false; msg.text = "تم مسح الربط لكثرة المحاولات الخاطئة"; finishAffinity(); return }
        msg.text = "كلمة السر خاطئة (${10 - n} محاولات متبقية)"
    }

    private fun biometric() {
        val ok = BiometricManager.from(this).canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_STRONG) == BiometricManager.BIOMETRIC_SUCCESS
        if (!ok) { msg.text = "البصمة غير متاحة على هذا الجهاز"; return }
        val prompt = BiometricPrompt(this, ContextCompat.getMainExecutor(this), object : BiometricPrompt.AuthenticationCallback() {
            override fun onAuthenticationSucceeded(r: BiometricPrompt.AuthenticationResult) { store.put("fails", "0"); Session.unlocked = true; finish() }
        })
        prompt.authenticate(BiometricPrompt.PromptInfo.Builder().setTitle("فتح OZ_HR").setSubtitle("المس مستشعر البصمة")
            .setNegativeButtonText("استخدم كلمة السر").setAllowedAuthenticators(BiometricManager.Authenticators.BIOMETRIC_STRONG).build())
    }

    private fun offerBiometric() {
        val can = BiometricManager.from(this).canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_STRONG) == BiometricManager.BIOMETRIC_SUCCESS
        if (!can) { finish(); return }
        androidx.appcompat.app.AlertDialog.Builder(this).setTitle("تفعيل البصمة").setMessage("هل تريد فتح التطبيق بالبصمة بدل كتابة كلمة السر؟")
            .setPositiveButton("نعم") { _, _ -> store.put("bio", "1"); finish() }.setNegativeButton("لاحقاً") { _, _ -> finish() }.setCancelable(false).show()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() { moveTaskToBack(true) }          // لا يمكن تجاوز القفل بزر الرجوع

    override fun onDestroy() { timer?.cancel(); super.onDestroy() }
}
