package com.ozhr.mobile

import android.os.Build
import android.os.Bundle
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import org.json.JSONObject
import java.util.UUID

/** الربط بالكمبيوتر: مسح QR (أو لصق نص الربط) ثم انتظار موافقة المدير على الكمبيوتر. */
class PairActivity : AppCompatActivity() {
    private lateinit var status: TextView
    @Volatile private var running = false

    private val scan = registerForActivityResult(ScanContract()) { r -> r.contents?.let { start(it) } }

    override fun onCreate(b: Bundle?) {
        super.onCreate(b); secureWindow()
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(C.BG); layoutDirection = View.LAYOUT_DIRECTION_RTL }
        root.addView(header("الربط بالكمبيوتر", "في البرنامج: ربط الجوال ← إنشاء كود ربط، ثم امسح الرمز"))
        root.addView(button("مسح رمز QR") {
            scan.launch(ScanOptions().setDesiredBarcodeFormats(ScanOptions.QR_CODE).setPrompt("وجّه الكاميرا نحو الرمز").setBeepEnabled(false).setOrientationLocked(false))
        })
        root.addView(text("أو الصق نص الربط الظاهر في البرنامج:", 13f, C.MUTED).apply { setPadding(dp(18), dp(12), dp(18), 0) })
        val paste = input("نص الربط")
        root.addView(paste)
        root.addView(button("بدء الربط", C.WHITE, C.INDIGO) { start(paste.text.toString().trim()) })
        status = text("", 14f, C.INK).apply { setPadding(dp(18), dp(10), dp(18), 0) }
        root.addView(status)
        setContentView(root)
    }

    private fun start(payload: String) {
        if (running) return
        val j = try { JSONObject(payload) } catch (e: Exception) { status.text = "نص الربط غير صالح"; return }
        val host = j.optString("h"); val port = j.optInt("p"); val code = j.optString("c"); val fp = j.optString("f")
        if (host.isEmpty() || port == 0 || code.length != 8 || fp.length != 64) { status.text = "نص الربط ناقص"; return }
        running = true; status.text = "جاري الاتصال بالكمبيوتر..."
        Thread {
            try {
                val store = Store(this)
                val dev = store.get("inst") ?: UUID.randomUUID().toString().also { store.put("inst", it) }
                val api = Api(host, port, fp)
                val r = JSONObject(api.json("POST", "/api/v1/pair", JSONObject().put("code", code).put("name", Build.MODEL ?: "جوال").put("dev", dev).put("cert", Guard.certHash(this)), signed = false))
                ui("بانتظار موافقة المدير على الكمبيوتر...")
                val end = System.currentTimeMillis() + 180_000
                while (System.currentTimeMillis() < end) {
                    Thread.sleep(2000)
                    val s = JSONObject(api.json("POST", "/api/v1/pair/status", JSONObject().put("pair_id", r.getString("pair_id")).put("poll", r.getString("poll")), signed = false))
                    when (s.optString("status")) {
                        "approved" -> {
                            store.put("host", host); store.put("port", port.toString()); store.put("fp", fp)
                            store.put("device", s.getString("device_id")); store.put("secret", s.getString("secret"))
                            runOnUiThread { running = false; finish() }
                            return@Thread
                        }
                        "rejected" -> { ui("رفض المدير طلب الربط"); running = false; return@Thread }
                    }
                }
                ui("انتهت المهلة دون موافقة"); running = false
            } catch (e: Exception) { ui("تعذّر الربط: ${e.message}"); running = false }
        }.start()
    }

    private fun ui(m: String) = runOnUiThread { status.text = m }
}
