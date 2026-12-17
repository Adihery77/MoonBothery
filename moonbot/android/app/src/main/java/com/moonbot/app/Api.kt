package com.moonbot.app

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody
import java.util.concurrent.TimeUnit

object Api {
    // Backend berjalan pada perangkat yang sama. Untuk server lain, ubah URL di menu koneksi.
    @Volatile var baseUrl: String = "http://127.0.0.1:8000/"
    @Volatile var appToken: String = ""
    private val client = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(12, TimeUnit.SECONDS)
        .build()

    suspend fun get(path: String): String = request(path, false)
    suspend fun post(path: String): String = request(path, true)

    private suspend fun request(path: String, isPost: Boolean): String = withContext(Dispatchers.IO) {
        val root = baseUrl.trim().let { if (it.endsWith("/")) it else "$it/" }
        val builder = Request.Builder().url(root + path.trimStart('/'))
        if (appToken.isNotBlank()) builder.header("X-API-Token", appToken)
        if (isPost) builder.post(RequestBody.create(null, ByteArray(0))) else builder.get()
        client.newCall(builder.build()).execute().use { response ->
            val body = response.body?.string().orEmpty()
            if (!response.isSuccessful) error("HTTP ${response.code}: ${body.take(180)}")
            body
        }
    }
}
