package com.ozhr.mobile

import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.Shader
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView

object C {
    const val INK = 0xFF1E1B4B.toInt(); const val MUTED = 0xFF4B5563.toInt(); const val INDIGO = 0xFF4F46E5.toInt(); const val VIOLET = 0xFF7C3AED.toInt()
    const val GREEN = 0xFF15803D.toInt(); const val RED = 0xFFB91C1C.toInt(); const val AMBER = 0xFFB45309.toInt(); const val WHITE = Color.WHITE
    const val SKY = 0xFF0369A1.toInt(); const val GLASS = 0xBFFFFFFF.toInt(); const val EDGE = 0xE6FFFFFF.toInt()
}

fun Context.dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

/** يمنع لقطات الشاشة وصورة التطبيق في قائمة التطبيقات الأخيرة. */
fun Activity.secureWindow() { window.setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE) }

/** خلفية زجاجية: تدرّج فاتح + كرات لونية ناعمة تظهر من خلف البطاقات الشفافة. */
class GlassBackground(c: Context) : View(c) {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    override fun onDraw(cv: Canvas) {
        val w = width.toFloat(); val h = height.toFloat()
        p.shader = LinearGradient(0f, 0f, w * 0.4f, h, intArrayOf(0xFFEEF2FF.toInt(), 0xFFF3E8FF.toInt(), 0xFFE0F2FE.toInt()), null, Shader.TileMode.CLAMP)
        cv.drawRect(0f, 0f, w, h, p)
        fun blob(x: Float, y: Float, r: Float, col: Int) {
            p.shader = RadialGradient(x, y, r, col, col and 0x00FFFFFF, Shader.TileMode.CLAMP); cv.drawCircle(x, y, r, p)
        }
        blob(w * 0.15f, h * 0.08f, w * 0.75f, 0x884F46E5.toInt()); blob(w * 0.95f, h * 0.38f, w * 0.7f, 0x667C3AED.toInt()); blob(w * 0.1f, h * 0.88f, w * 0.8f, 0x660EA5E9.toInt())
    }
}

fun Context.glassRoot(content: View): FrameLayout = FrameLayout(this).apply {
    layoutDirection = View.LAYOUT_DIRECTION_RTL
    addView(GlassBackground(context), FrameLayout.LayoutParams(-1, -1)); addView(content, FrameLayout.LayoutParams(-1, -1))
}

fun Context.glass(radius: Int = 22, fill: Int = C.GLASS): GradientDrawable = GradientDrawable().apply {
    setColor(fill); cornerRadius = dp(radius).toFloat(); setStroke(dp(1), C.EDGE)
}

fun Context.solid(color: Int, radius: Int = 16): GradientDrawable = GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }

fun Context.gradient(r: Int = 16): GradientDrawable = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(C.INDIGO, C.VIOLET)).apply { cornerRadius = dp(r).toFloat() }

fun Context.text(t: String, size: Float = 14f, color: Int = C.INK, bold: Boolean = false): TextView = TextView(this).apply {
    text = t; textSize = size; setTextColor(color); if (bold) typeface = Typeface.DEFAULT_BOLD; textDirection = View.TEXT_DIRECTION_RTL
}

fun Context.icon(res: Int, tint: Int, size: Int = 22): ImageView = ImageView(this).apply {
    setImageResource(res); setColorFilter(tint); layoutParams = LinearLayout.LayoutParams(dp(size), dp(size))
}

/** شعار OZ في شارة متدرجة. */
fun Context.logo(size: Int = 44): TextView = text("OZ", size * 0.36f, C.WHITE, true).apply {
    gravity = Gravity.CENTER; background = gradient(size / 3); layoutParams = LinearLayout.LayoutParams(dp(size), dp(size))
}

/** رأس الصفحة: الشعار + العنوان + سطر يشرح ما في الصفحة. */
fun Context.header(title: String, sub: String = ""): LinearLayout = LinearLayout(this).apply {
    orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(20), dp(40), dp(20), dp(10))
    addView(logo(46))
    addView(LinearLayout(context).apply {
        orientation = LinearLayout.VERTICAL; setPadding(dp(12), 0, 0, 0)
        addView(text(title, 22f, C.INK, true)); if (sub.isNotEmpty()) addView(text(sub, 12.5f, C.MUTED))
    })
}

fun Context.section(title: String, hint: String = ""): LinearLayout = LinearLayout(this).apply {
    orientation = LinearLayout.VERTICAL; setPadding(dp(22), dp(14), dp(22), dp(2))
    addView(text(title, 15f, C.INK, true)); if (hint.isNotEmpty()) addView(text(hint, 12f, C.MUTED))
}

fun Context.card(): LinearLayout = LinearLayout(this).apply {
    orientation = LinearLayout.VERTICAL; background = glass(); elevation = dp(3).toFloat(); setPadding(dp(16), dp(13), dp(16), dp(13))
    layoutParams = LinearLayout.LayoutParams(-1, -2).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
}

fun Context.button(t: String, kind: Int = 0, onClick: () -> Unit): Button = Button(this).apply {
    text = t; isAllCaps = false; textSize = 15f; typeface = Typeface.DEFAULT_BOLD; stateListAnimator = null
    when (kind) {
        0 -> { setTextColor(C.WHITE); background = gradient(16); elevation = dp(4).toFloat() }                                  // أساسي
        1 -> { setTextColor(C.INDIGO); background = glass(16) }                                                                  // زجاجي
        2 -> { setTextColor(C.RED); background = solid(0xFFFEE2E2.toInt(), 16) }                                                // خطر
        else -> { setTextColor(C.WHITE); background = solid(C.GREEN, 16) }                                                       // موافقة
    }
    layoutParams = LinearLayout.LayoutParams(-1, dp(50)).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
    setOnClickListener { onClick() }
}

fun Context.input(hint: String, password: Boolean = false): EditText = EditText(this).apply {
    this.hint = hint; setSingleLine(); setPadding(dp(16), 0, dp(16), 0); setTextColor(C.INK); setHintTextColor(C.MUTED); background = glass(16, 0xE6FFFFFF.toInt())
    inputType = if (password) InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD else InputType.TYPE_CLASS_TEXT
    layoutParams = LinearLayout.LayoutParams(-1, dp(52)).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
    textDirection = View.TEXT_DIRECTION_LTR; gravity = Gravity.START or Gravity.CENTER_VERTICAL
}

fun Context.chip(t: String, fg: Int, bgc: Int): TextView = text(t, 12f, fg, true).apply { background = solid(bgc, 20); setPadding(dp(11), dp(4), dp(11), dp(4)) }

/** شريحة تصفية قابلة للنقر (مختارة = لون التطبيق). */
fun Context.filterChip(t: String, on: Boolean, click: () -> Unit): TextView = text(t, 13f, if (on) C.WHITE else C.INK, true).apply {
    background = if (on) gradient(20) else glass(20); setPadding(dp(14), dp(7), dp(14), dp(7)); setOnClickListener { click() }
    layoutParams = LinearLayout.LayoutParams(-2, -2).apply { setMargins(dp(4), dp(4), dp(4), dp(4)) }
}

fun Context.row(vararg v: View): LinearLayout = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; v.forEach { addView(it) } }

fun Context.spacer(): View = View(this).apply { layoutParams = LinearLayout.LayoutParams(0, 1, 1f) }

fun ViewGroup.addAll(vararg v: View) { v.forEach { addView(it) } }

/** رسالة توضيحية عند عدم وجود بيانات. */
fun Context.empty(icon: Int, title: String, hint: String): LinearLayout = card().apply {
    gravity = Gravity.CENTER; setPadding(dp(20), dp(28), dp(20), dp(28))
    addView(icon(icon, C.INDIGO, 36)); addView(text(title, 15f, C.INK, true).apply { gravity = Gravity.CENTER; setPadding(0, dp(8), 0, 0) })
    addView(text(hint, 12.5f, C.MUTED).apply { gravity = Gravity.CENTER })
}
