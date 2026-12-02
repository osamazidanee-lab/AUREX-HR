package com.ozhr.mobile

import android.app.Activity
import android.content.Context
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView

object C {
    const val INK = 0xFF1E1B4B.toInt(); const val MUTED = 0xFF4B5563.toInt(); const val INDIGO = 0xFF4F46E5.toInt(); const val VIOLET = 0xFF7C3AED.toInt()
    const val BG = 0xFFF4F5FB.toInt(); const val GREEN = 0xFF15803D.toInt(); const val RED = 0xFFB91C1C.toInt(); const val AMBER = 0xFFB45309.toInt(); const val WHITE = Color.WHITE
    const val LINE = 0xFFC7D2FE.toInt()
}

fun Context.dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

/** يمنع لقطات الشاشة وصورة التطبيق في قائمة التطبيقات الأخيرة. */
fun Activity.secureWindow() { window.setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE) }

fun Context.bg(color: Int, radius: Int = 16): GradientDrawable = GradientDrawable().apply { setColor(color); cornerRadius = dp(radius).toFloat() }

fun Context.header(title: String, sub: String = ""): LinearLayout = LinearLayout(this).apply {
    orientation = LinearLayout.VERTICAL; setPadding(dp(20), dp(44), dp(20), dp(18))
    background = GradientDrawable(GradientDrawable.Orientation.TL_BR, intArrayOf(C.INDIGO, C.VIOLET))
    addView(text(title, 24f, C.WHITE, true))
    if (sub.isNotEmpty()) addView(text(sub, 13f, 0xFFE0E7FF.toInt()))
}

fun Context.text(t: String, size: Float = 14f, color: Int = C.INK, bold: Boolean = false): TextView = TextView(this).apply {
    text = t; textSize = size; setTextColor(color); if (bold) typeface = Typeface.DEFAULT_BOLD; textDirection = View.TEXT_DIRECTION_RTL
}

fun Context.card(): LinearLayout = LinearLayout(this).apply {
    orientation = LinearLayout.VERTICAL; background = bg(C.WHITE); setPadding(dp(14), dp(12), dp(14), dp(12))
    layoutParams = LinearLayout.LayoutParams(-1, -2).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
}

fun Context.button(t: String, bgc: Int = C.INDIGO, fg: Int = C.WHITE, onClick: () -> Unit): Button = Button(this).apply {
    text = t; setTextColor(fg); background = bg(bgc, 14); isAllCaps = false; textSize = 15f; typeface = Typeface.DEFAULT_BOLD
    layoutParams = LinearLayout.LayoutParams(-1, dp(50)).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
    setOnClickListener { onClick() }
}

fun Context.input(hint: String, password: Boolean = false, numeric: Boolean = false): EditText = EditText(this).apply {
    this.hint = hint; setSingleLine(); setPadding(dp(14), 0, dp(14), 0); setTextColor(C.INK); setHintTextColor(C.MUTED)
    background = bg(C.WHITE, 14).also { (it as GradientDrawable).setStroke(dp(1), C.LINE) }
    inputType = if (password) InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD else if (numeric) InputType.TYPE_CLASS_NUMBER else InputType.TYPE_CLASS_TEXT
    layoutParams = LinearLayout.LayoutParams(-1, dp(50)).apply { setMargins(dp(16), dp(6), dp(16), dp(6)) }
    textDirection = View.TEXT_DIRECTION_LTR; gravity = Gravity.START or Gravity.CENTER_VERTICAL
}

fun Context.chip(t: String, fg: Int, bgc: Int): TextView = text(t, 12f, fg, true).apply { background = bg(bgc, 20); setPadding(dp(10), dp(3), dp(10), dp(3)) }

fun Context.row(vararg v: View): LinearLayout = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; v.forEach { addView(it) } }

fun Context.spacer(): View = View(this).apply { layoutParams = LinearLayout.LayoutParams(0, 1, 1f) }

fun ViewGroup.addAll(vararg v: View) { v.forEach { addView(it) } }
