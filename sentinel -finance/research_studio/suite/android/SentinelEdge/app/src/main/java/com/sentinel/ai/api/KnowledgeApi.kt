package com.sentinel.ai.api

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.GET

data class SyncResponse(
    val latest_version: String,
    val download_url: String,
    val size_bytes: Long
)

interface KnowledgeApi {
    @GET("/sync/check")
    suspend fun checkUpdate(): SyncResponse
}

object RetrofitClient {
    private const val BASE_URL = "http://10.0.2.2:8000/" // Localhost for Emulator

    val api: KnowledgeApi by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(KnowledgeApi::class.java)
    }
}
