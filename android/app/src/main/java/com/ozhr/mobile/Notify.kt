package com.ozhr.mobile

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.media.AudioAttributes
import android.media.RingtoneManager
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import org.json.JSONArray
import org.json.JSONObject

object Notifier {
    const val ALERTS = "alerts_v1"
    const val WATCH = "watch_v1"

    fun channels(c: Context) {
        if (Build.VERSION.SDK_INT < 26) return
        val nm = c.getSystemService(NotificationManager::class.java)
        val snd = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)
        nm.createNotificationChannel(NotificationChannel(ALERTS, "تنبيهات الحضور والطلبات", NotificationManager.IMPORTANCE_HIGH).apply {
            description = "تأخر موظف، طلب إجازة جديد — بصوت واهتزاز"
            setSound(snd, AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())
            enableVibration(true); vibrationPattern = longArrayOf(0, 300, 150, 300)
            lockscreenVisibility = Notification.VISIBILITY_PRIVATE
        })
        nm.createNotificationChannel(NotificationChannel(WATCH, "المراقبة في الخلفية", NotificationManager.IMPORTANCE_MIN).apply { description = "إشعار صامت يُبقي التنبيهات تعمل"; setShowBadge(false) })
    }

    fun allowed(c: Context) = Build.VERSION.SDK_INT < 33 || ContextCompat.checkSelfPermission(c, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED

    fun open(c: Context): PendingIntent =
        PendingIntent.getActivity(c, 0, Intent(c, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)

    /** إشعار بصوت. الوصف عام عند شاشة القفل. */
    fun alert(c: Context, id: Int, title: String, body: String) {
        if (!allowed(c)) return
        channels(c)
        val n = NotificationCompat.Builder(c, ALERTS).setSmallIcon(R.drawable.ic_launcher).setContentTitle(title).setContentText(body)
            .setStyle(NotificationCompat.BigTextStyle().bigText(body)).setPriority(NotificationCompat.PRIORITY_HIGH).setDefaults(Notification.DEFAULT_ALL)
            .setCategory(NotificationCompat.CATEGORY_MESSAGE).setAutoCancel(true).setContentIntent(open(c))
            .setVisibility(NotificationCompat.VISIBILITY_PRIVATE)
            .setPublicVersion(NotificationCompat.Builder(c, ALERTS).setSmallIcon(R.drawable.ic_launcher).setContentTitle("OZ_HR").setContentText("لديك تنبيه جديد").build()).build()
        c.getSystemService(NotificationManager::class.java).notify(id, n)
    }

    fun enabled(s: Store) = s.get("notify") != "0"

    fun start(c: Context) {
        val s = Store(c)
        if (!s.paired || !enabled(s) || !allowed(c)) return
        try { ContextCompat.startForegroundService(c, Intent(c, WatchService::class.java)) } catch (_: Exception) {}
    }

    fun stop(c: Context) { c.stopService(Intent(c, WatchService::class.java)) }
}

class WatchService : Service() {
    @Volatile private var run = false
    private var th: Thread? = null

    override fun onBind(i: Intent?): IBinder? = null

    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {
        Notifier.channels(this)
        val n = NotificationCompat.Builder(this, Notifier.WATCH).setSmallIcon(R.drawable.ic_launcher).setContentTitle("OZ_HR يراقب التنبيهات")
            .setContentText("متصل بالكمبيوتر").setOngoing(true).setPriority(NotificationCompat.PRIORITY_MIN).setContentIntent(Notifier.open(this)).build()
        try {
            if (Build.VERSION.SDK_INT >= 29) startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC) else startForeground(1, n)
        } catch (e: Exception) { stopSelf(); return START_NOT_STICKY }
        if (!run) { run = true; th = Thread { loop() }.also { it.isDaemon = true; it.start() } }
        return START_STICKY
    }

    override fun onDestroy() { run = false; th?.interrupt(); super.onDestroy() }

    private fun loop() {
        val st = Store(this)
        var first = true
        while (run) {
            try {
                if (!st.paired || !Notifier.enabled(st)) { stopSelf(); return }
                val api = Api.from(st)
                if (api != null) { check(st, api, first); first = false }
            } catch (_: InterruptedException) { return } catch (_: Exception) {}
            try { Thread.sleep(45_000) } catch (_: InterruptedException) { return }
        }
    }

    private fun seen(st: Store, k: String): MutableSet<String> = (st.get(k) ?: "").split(",").filter { it.isNotEmpty() }.toMutableSet()

    private fun check(st: Store, api: Api, first: Boolean) {
        // طلبات جديدة
        val reqs = JSONArray(api.json("GET", "/api/v1/requests"))
        val old = seen(st, "n_req"); val cur = mutableSetOf<String>()
        var fresh = 0; var who = ""
        for (i in 0 until reqs.length()) { val o = reqs.getJSONObject(i); val id = o.optString("id"); cur.add(id)
            if (id !in old) { fresh++; who = o.optString("emp") + " — " + o.optString("kind") } }
        st.put("n_req", cur.joinToString(","))
        if (fresh > 0 && !first) Notifier.alert(this, 100, if (fresh == 1) "طلب جديد بانتظار موافقتك" else "$fresh طلبات جديدة", if (fresh == 1) who else "افتح التطبيق لمراجعتها")
        // متأخرون جدد اليوم
        val now = JSONObject(api.json("GET", "/api/v1/now"))
        val day = now.optString("date"); val oldL = seen(st, "n_late_" + day); val curL = mutableSetOf<String>()
        val late = now.optJSONArray("late_list") ?: JSONArray()
        val names = mutableListOf<String>()
        for (i in 0 until late.length()) { val o = late.getJSONObject(i); val k = o.optString("code"); curL.add(k); if (k !in oldL) names.add(o.optString("name")) }
        st.put("n_late_" + day, curL.joinToString(","))
        if (names.isNotEmpty() && !first) Notifier.alert(this, 101, if (names.size == 1) "تأخر موظف" else "تأخر ${names.size} موظفين", names.take(4).joinToString("، "))
    }
}

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) { if (i.action == Intent.ACTION_BOOT_COMPLETED) Notifier.start(c) }
}
