package com.ozhr.mobile

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.Calendar

class MainActivity : AppCompatActivity() {
    private lateinit var store: Store
    private lateinit var content: LinearLayout
    private lateinit var titleBox: LinearLayout
    private lateinit var tabs: List<TextView>
    private var tab = 0
    private var gen = 0
    private var month = Calendar.getInstance().let { "%04d-%02d".format(it.get(Calendar.YEAR), it.get(Calendar.MONTH) + 1) }
    private val names = listOf("الرئيسية", "الموظفون", "الطلبات", "التقارير", "الإعدادات")

    override fun onCreate(b: Bundle?) {
        super.onCreate(b); secureWindow(); store = Store(this)
        val root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(C.BG); layoutDirection = View.LAYOUT_DIRECTION_RTL }
        titleBox = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(8), 0, dp(16)) }
        val scroll = ScrollView(this).apply { addView(content); layoutParams = LinearLayout.LayoutParams(-1, 0, 1f) }
        val nav = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setBackgroundColor(C.WHITE); setPadding(0, dp(8), 0, dp(8)) }
        tabs = names.mapIndexed { i, n ->
            text(n, 12f, C.MUTED, true).apply { gravity = Gravity.CENTER; setPadding(0, dp(10), 0, dp(10)); layoutParams = LinearLayout.LayoutParams(0, -2, 1f); setOnClickListener { select(i) } }
        }
        tabs.forEach { nav.addView(it) }
        root.addAll(titleBox, scroll, nav)
        setContentView(root)
    }

    override fun onStart() {
        super.onStart()
        if (Session.unlocked && Session.bgAt > 0 && System.currentTimeMillis() - Session.bgAt > Session.AUTO_LOCK_MS) Session.unlocked = false
    }

    override fun onStop() { super.onStop(); if (Session.unlocked) Session.bgAt = System.currentTimeMillis() }

    override fun onResume() { super.onResume(); gate() }

    private fun gate() {
        Guard.check(this)?.let { m ->
            AlertDialog.Builder(this).setTitle("لا يمكن تشغيل التطبيق").setMessage(m).setCancelable(false).setPositiveButton("إغلاق") { _, _ -> finishAffinity() }.show(); return
        }
        if (!store.paired) { startActivity(Intent(this, PairActivity::class.java)); return }
        if (!store.hasPin || !Session.unlocked) { Session.bgAt = 0; startActivity(Intent(this, LockActivity::class.java)); return }
        Session.bgAt = 0
        select(tab)
    }

    private fun select(i: Int) {
        tab = i; gen++
        tabs.forEachIndexed { k, t -> t.setTextColor(if (k == i) C.INDIGO else C.MUTED) }
        titleBox.removeAllViews(); titleBox.addView(header("OZ_HR — " + names[i], "")); content.removeAllViews()
        when (i) { 0 -> home(); 1 -> employees(); 2 -> requests(); 3 -> reports(); else -> settings() }
    }

    private fun load(path: String, render: (String) -> Unit) {
        val my = gen; content.removeAllViews(); content.addView(text("جاري التحميل...", 14f, C.MUTED).apply { setPadding(dp(20), dp(20), dp(20), 0) })
        val api = Api.from(store) ?: return
        Thread {
            try {
                val s = api.json("GET", path)
                runOnUiThread { if (my == gen) { content.removeAllViews(); render(s) } }
            } catch (e: Exception) {
                runOnUiThread {
                    if (my == gen) {
                        content.removeAllViews()
                        content.addView(card().apply { addView(text("تعذّر الاتصال بالكمبيوتر", 15f, C.RED, true)); addView(text(e.message ?: "", 13f, C.MUTED)) })
                        content.addView(button("إعادة المحاولة") { select(tab) })
                    }
                }
            }
        }.start()
    }

    private fun stat(label: String, value: Int, color: Int): LinearLayout = card().apply {
        layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { setMargins(dp(6), dp(6), dp(6), dp(6)) }
        addView(text(label, 13f, C.MUTED)); addView(text(value.toString(), 32f, color, true))
    }

    private fun home() = load("/api/v1/now") { s ->
        val j = JSONObject(s)
        content.addView(text("${j.optString("date")}  ·  ${j.optString("time")}", 13f, C.MUTED).apply { setPadding(dp(20), 0, dp(20), 0) })
        content.addView(LinearLayout(this).apply { setPadding(dp(10), 0, dp(10), 0); addAll(stat("موجودون", j.optInt("inside"), C.GREEN), stat("غائبون", j.optInt("absent"), C.RED)) })
        content.addView(LinearLayout(this).apply { setPadding(dp(10), 0, dp(10), 0); addAll(stat("متأخرون", j.optInt("late"), C.AMBER), stat("انصرفوا", j.optInt("left"), C.INDIGO)) })
        listBlock("الغائبون اليوم", j.optJSONArray("absent_list")) { o -> o.optString("name") to "لم يبصم" }
        listBlock("المتأخرون", j.optJSONArray("late_list")) { o -> o.optString("name") to "بصم ${o.optString("first")} — تأخير ${o.optInt("late")} د" }
        checkUpdate()
    }

    private fun listBlock(title: String, a: JSONArray?, f: (JSONObject) -> Pair<String, String>) {
        if (a == null || a.length() == 0) return
        content.addView(text(title, 15f, C.INK, true).apply { setPadding(dp(20), dp(12), dp(20), dp(2)) })
        for (i in 0 until a.length()) { val (n, d) = f(a.getJSONObject(i)); content.addView(card().apply { addView(text(n, 14f, C.INK, true)); addView(text(d, 12f, C.MUTED)) }) }
    }

    private fun employees() = load("/api/v1/employees") { s ->
        val a = JSONArray(s); val list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val q = input("ابحث بالاسم أو الرقم")
        fun fill(f: String) {
            list.removeAllViews()
            for (i in 0 until a.length()) {
                val o = a.getJSONObject(i)
                if (f.isNotEmpty() && !(o.optString("name").contains(f) || o.optString("code").contains(f))) continue
                val (lab, col, bgc) = when (o.optString("state")) {
                    "in" -> Triple("موجود", 0xFF166534.toInt(), 0xFFDCFCE7.toInt()); "late" -> Triple("متأخر", 0xFF92400E.toInt(), 0xFFFEF3C7.toInt())
                    "absent" -> Triple("غائب", 0xFF991B1B.toInt(), 0xFFFEE2E2.toInt()); "left" -> Triple("انصرف", 0xFF3730A3.toInt(), 0xFFE0E7FF.toInt())
                    else -> Triple("—", C.MUTED, 0xFFE5E7EB.toInt())
                }
                list.addView(card().apply {
                    addView(row(LinearLayout(context).apply { orientation = LinearLayout.VERTICAL; layoutParams = LinearLayout.LayoutParams(0, -2, 1f)
                        addView(text(o.optString("name"), 14f, C.INK, true)); addView(text("رقم ${o.optString("code")} · ${o.optString("job")}", 12f, C.MUTED)) }, chip(lab, col, bgc)))
                    setOnClickListener { employeeCard(o.getInt("id")) }
                })
            }
        }
        q.addTextChangedListener(object : android.text.TextWatcher {
            override fun afterTextChanged(e: android.text.Editable?) { fill(e.toString().trim()) }
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
        })
        content.addView(q); content.addView(list); fill("")
    }

    private fun employeeCard(id: Int) {
        gen++; val my = gen
        load("/api/v1/employees/$id?month=$month") { s ->
            val j = JSONObject(s)
            content.addView(button("رجوع", C.WHITE, C.INDIGO) { select(1) })
            content.addView(card().apply {
                addView(text(j.optString("name"), 20f, C.INK, true)); addView(text("رقم ${j.optString("code")} · ${j.optString("month")}", 13f, C.MUTED))
            })
            fun line(k: String, v: String) = content.addView(card().apply { addView(row(text(k, 14f, C.MUTED), spacer(), text(v, 14f, C.INK, true))) })
            line("أيام الدوام", "${j.optInt("days_worked")} من ${j.optInt("work_days")}"); line("الغياب", j.optInt("absent").toString())
            line("أيام التأخر", j.optInt("late_days").toString()); line("الإجازات", j.optInt("leave_days").toString())
            line("ساعات العمل", j.optDouble("hours").toString()); line("الإضافي (ساعة)", j.optDouble("ot_hours").toString())
            line("سلف جديدة", "${j.optInt("loans_new_count")} (${j.optDouble("loans_new_amount")})")
            line("قسط الشهر · المتبقي", "${j.optDouble("loan_installment")} · ${j.optDouble("loan_remaining")}")
            content.addView(card().apply { background = bg(C.INDIGO); addView(row(text("صافي الراتب", 14f, C.WHITE), spacer(), text(j.optDouble("net").toString(), 26f, C.WHITE, true))) })
        }
        if (my != gen) return
    }

    private fun requests() = load("/api/v1/requests") { s ->
        val a = JSONArray(s)
        if (a.length() == 0) content.addView(text("لا توجد طلبات بانتظار الموافقة", 14f, C.MUTED).apply { setPadding(dp(20), dp(20), dp(20), 0) })
        for (i in 0 until a.length()) {
            val o = a.getJSONObject(i); val id = o.getInt("id")
            content.addView(card().apply {
                addView(text("إجازة ${o.optString("kind")}", 15f, C.INK, true))
                addView(text("${o.optString("emp")} · من ${o.optString("start")} إلى ${o.optString("end")} (${o.optInt("days")} يوم)", 13f, C.MUTED))
                if (o.optString("note").isNotEmpty()) addView(text(o.optString("note"), 12f, C.MUTED))
                addView(row(
                    button("موافقة", C.GREEN) { decide(id, "approve") }.apply { layoutParams = LinearLayout.LayoutParams(0, dp(46), 1f).apply { setMargins(dp(4), dp(8), dp(4), 0) } },
                    button("رفض", 0xFFFEE2E2.toInt(), C.RED) { decide(id, "reject") }.apply { layoutParams = LinearLayout.LayoutParams(0, dp(46), 1f).apply { setMargins(dp(4), dp(8), dp(4), 0) } }))
            })
        }
    }

    private fun decide(id: Int, act: String) {
        val api = Api.from(store) ?: return
        Thread {
            try { api.json("POST", "/api/v1/requests/$id", JSONObject().put("action", act)); runOnUiThread { select(2) } }
            catch (e: Exception) { runOnUiThread { Toast.makeText(this, e.message ?: "فشل", Toast.LENGTH_LONG).show() } }
        }.start()
    }

    private fun shift(d: Int) {
        val c = Calendar.getInstance().apply { set(month.substring(0, 4).toInt(), month.substring(5).toInt() - 1, 1); add(Calendar.MONTH, d) }
        month = "%04d-%02d".format(c.get(Calendar.YEAR), c.get(Calendar.MONTH) + 1); select(3)
    }

    private fun reports() = load("/api/v1/reports/monthly?month=$month") { s ->
        val j = JSONObject(s)
        content.addView(row(button("‹", C.WHITE, C.INDIGO) { shift(-1) }.apply { layoutParams = LinearLayout.LayoutParams(dp(60), dp(46)) }, spacer(),
            text(month, 18f, C.INK, true), spacer(), button("›", C.WHITE, C.INDIGO) { shift(1) }.apply { layoutParams = LinearLayout.LayoutParams(dp(60), dp(46)) }).apply { setPadding(dp(16), 0, dp(16), 0) })
        content.addView(card().apply { background = bg(C.INDIGO); addView(text("إجمالي الرواتب الصافية", 13f, C.WHITE)); addView(text(j.optDouble("total_net").toString(), 30f, C.WHITE, true)) })
        content.addView(text("كشف الرواتب", 15f, C.INK, true).apply { setPadding(dp(20), dp(12), dp(20), dp(2)) })
        val p = j.optJSONArray("payroll") ?: JSONArray()
        for (i in 0 until p.length()) { val o = p.getJSONObject(i); content.addView(card().apply { addView(row(text(o.optString("name"), 14f, C.INK), spacer(), text(o.optDouble("net").toString(), 14f, C.INK, true))) }) }
        content.addView(text("الحضور", 15f, C.INK, true).apply { setPadding(dp(20), dp(12), dp(20), dp(2)) })
        val e = j.optJSONArray("employees") ?: JSONArray()
        for (i in 0 until e.length()) { val o = e.getJSONObject(i); content.addView(card().apply { addView(text(o.optString("name"), 14f, C.INK, true)); addView(text("أيام ${o.optInt("days")} · غياب ${o.optInt("absent")} · تأخير ${o.optInt("late_min")} د · إضافي ${o.optDouble("ot")} س", 12f, C.MUTED)) }) }
    }

    private fun settings() {
        content.addView(card().apply { addView(text("نسخة التطبيق ${BuildConfig.VERSION_NAME}", 14f, C.INK, true)); addView(text("متصل بـ ${store.get("host")}:${store.get("port")}", 12f, C.MUTED)) })
        content.addView(button(if (store.biometric) "إيقاف الفتح بالبصمة" else "تفعيل الفتح بالبصمة", C.WHITE, C.INDIGO) { store.put("bio", if (store.biometric) "0" else "1"); select(4) })
        content.addView(button("تغيير كلمة السر", C.WHITE, C.INDIGO) { changePin() })
        content.addView(button("فحص التحديثات", C.WHITE, C.INDIGO) { checkUpdate(true) })
        content.addView(button("قفل التطبيق الآن", C.INDIGO) { Session.unlocked = false; gate() })
        content.addView(button("إلغاء الربط ومسح البيانات", 0xFFFEE2E2.toInt(), C.RED) {
            AlertDialog.Builder(this).setTitle("إلغاء الربط").setMessage("سيُمسح الربط من هذا الجوال ويلزم ربطه من جديد. متابعة؟")
                .setPositiveButton("نعم") { _, _ -> store.wipe(); Session.unlocked = false; gate() }.setNegativeButton("لا", null).show()
        })
    }

    private fun changePin() {
        val old = EditText(this).apply { hint = "كلمة السر الحالية"; inputType = 129 }
        val nw = EditText(this).apply { hint = "كلمة السر الجديدة (6 أحرف+)"; inputType = 129 }
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(20), dp(8), dp(20), 0); addAll(old, nw) }
        AlertDialog.Builder(this).setTitle("تغيير كلمة السر").setView(box).setPositiveButton("حفظ") { _, _ ->
            if (!store.checkPin(old.text.toString())) Toast.makeText(this, "كلمة السر الحالية خاطئة", Toast.LENGTH_LONG).show()
            else if (nw.text.length < 6) Toast.makeText(this, "كلمة السر قصيرة", Toast.LENGTH_LONG).show()
            else { store.savePin(nw.text.toString()); Toast.makeText(this, "تم التغيير", Toast.LENGTH_SHORT).show() }
        }.setNegativeButton("إلغاء", null).show()
    }

    private fun newer(a: String, b: String): Boolean {
        val x = a.split(".").map { it.toIntOrNull() ?: 0 }; val y = b.split(".").map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(x.size, y.size)) { val p = x.getOrElse(i) { 0 }; val q = y.getOrElse(i) { 0 }; if (p != q) return p > q }
        return false
    }

    private fun checkUpdate(manual: Boolean = false) {
        val api = Api.from(store) ?: return
        Thread {
            try {
                val j = JSONObject(api.json("GET", "/api/v1/app/version")); val v = j.optString("version"); val sha = j.optString("sha256")
                runOnUiThread {
                    if (v.isNotEmpty() && newer(v, BuildConfig.VERSION_NAME) && sha.isNotEmpty()) {
                        content.addView(card().apply {
                            addView(text("تحديث متاح: النسخة $v", 15f, C.INK, true)); addView(text("يُحمَّل من الكمبيوتر مباشرة.", 12f, C.MUTED))
                            addView(button("تحديث الآن") { download(sha) })
                        })
                    } else if (manual) Toast.makeText(this, "أنت على أحدث نسخة", Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) { if (manual) runOnUiThread { Toast.makeText(this, e.message ?: "فشل الفحص", Toast.LENGTH_LONG).show() } }
        }.start()
    }

    private fun download(sha: String) {
        val api = Api.from(store) ?: return
        Toast.makeText(this, "جاري تحميل التحديث...", Toast.LENGTH_SHORT).show()
        Thread {
            try {
                val bytes = api.call("GET", "/api/v1/app/apk")
                if (sha256Hex(bytes) != sha) throw ApiEx(0, "ملف التحديث تالف")
                val f = File(File(cacheDir, "updates").apply { mkdirs() }, "OZ_HR.apk"); f.writeBytes(bytes)
                runOnUiThread { install(f) }
            } catch (e: Exception) { runOnUiThread { Toast.makeText(this, e.message ?: "فشل التحميل", Toast.LENGTH_LONG).show() } }
        }.start()
    }

    private fun install(f: File) {
        if (!packageManager.canRequestPackageInstalls()) {
            Toast.makeText(this, "اسمح بتثبيت التطبيقات من هذا المصدر ثم أعد الضغط على تحديث", Toast.LENGTH_LONG).show()
            startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:$packageName"))); return
        }
        val uri = FileProvider.getUriForFile(this, "$packageName.files", f)
        startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK))
    }
}
