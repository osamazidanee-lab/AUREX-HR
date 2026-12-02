package com.ozhr.mobile

import org.json.JSONObject
import java.net.URL
import java.security.MessageDigest
import java.security.SecureRandom
import java.security.cert.CertificateException
import java.security.cert.X509Certificate
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec
import javax.net.ssl.HostnameVerifier
import javax.net.ssl.HttpsURLConnection
import javax.net.ssl.SSLContext
import javax.net.ssl.TrustManager
import javax.net.ssl.X509TrustManager

class ApiEx(val code: Int, msg: String) : Exception(msg)

/** اتصال مشفّر بالكمبيوتر: تثبيت بصمة الشهادة (Pinning) + توقيع كل طلب بـ HMAC (الوقت + nonce) — السرّ نفسه لا يُرسل أبداً. */
class Api(private val host: String, private val port: Int, private val fp: String, private val device: String? = null, private val secret: String? = null) {
    private val rnd = SecureRandom()

    private fun open(path: String): HttpsURLConnection {
        val tm = object : X509TrustManager {
            override fun checkClientTrusted(c: Array<X509Certificate>, a: String) {}
            override fun checkServerTrusted(c: Array<X509Certificate>, a: String) {
                if (c.isEmpty() || !MessageDigest.isEqual(sha256Hex(c[0].encoded).toByteArray(), fp.lowercase().toByteArray()))
                    throw CertificateException("بصمة الخادم لا تطابق")
            }
            override fun getAcceptedIssuers(): Array<X509Certificate> = arrayOf()
        }
        val ctx = SSLContext.getInstance("TLS").apply { init(null, arrayOf<TrustManager>(tm), SecureRandom()) }
        val c = URL("https://$host:$port$path").openConnection() as HttpsURLConnection
        c.sslSocketFactory = ctx.socketFactory
        c.hostnameVerifier = HostnameVerifier { _, _ -> true }     // الهوية مثبّتة بالبصمة لا بالاسم
        c.connectTimeout = 8000; c.readTimeout = 20000
        return c
    }

    private fun sign(method: String, path: String, ts: Long, nonce: String, body: ByteArray): String {
        val msg = listOf(method, path, ts.toString(), nonce, sha256Hex(body)).joinToString("\n")
        val mac = Mac.getInstance("HmacSHA256"); mac.init(SecretKeySpec(secret!!.toByteArray(), "HmacSHA256"))
        return mac.doFinal(msg.toByteArray()).joinToString("") { "%02x".format(it) }
    }

    fun call(method: String, path: String, json: JSONObject? = null, signed: Boolean = true): ByteArray {
        val body = json?.toString()?.toByteArray(Charsets.UTF_8) ?: ByteArray(0)
        val c = open(path)
        try {
            c.requestMethod = method
            if (signed) {
                val ts = System.currentTimeMillis() / 1000
                val nonce = ByteArray(12).also { rnd.nextBytes(it) }.joinToString("") { "%02x".format(it) }
                c.setRequestProperty("X-Device", device); c.setRequestProperty("X-Ts", ts.toString())
                c.setRequestProperty("X-Nonce", nonce); c.setRequestProperty("X-Sig", sign(method, path, ts, nonce, body))
            }
            if (method == "POST") { c.doOutput = true; c.setRequestProperty("Content-Type", "application/json"); c.outputStream.use { it.write(body) } }
            val code = c.responseCode
            val data = (if (code < 400) c.inputStream else c.errorStream)?.use { it.readBytes() } ?: ByteArray(0)
            if (code >= 400) {
                val m = try { JSONObject(String(data, Charsets.UTF_8)).optString("error", "خطأ") } catch (e: Exception) { "خطأ $code" }
                throw ApiEx(code, if (code == 401) "$m — تأكد أن وقت الجوال مضبوط تلقائياً، وأن الجهاز ما زال مرتبطاً" else m)
            }
            return data
        } finally { c.disconnect() }
    }

    fun json(method: String, path: String, body: JSONObject? = null, signed: Boolean = true): String = String(call(method, path, body, signed), Charsets.UTF_8)

    companion object {
        fun from(s: Store): Api? {
            if (!s.paired) return null
            return Api(s.get("host") ?: return null, (s.get("port") ?: return null).toInt(), s.get("fp") ?: return null, s.get("device"), s.get("secret"))
        }
    }
}
