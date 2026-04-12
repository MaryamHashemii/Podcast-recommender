package com.podcast.recommender.di

import com.podcast.recommender.data.remote.api.ITunesApi
import com.podcast.recommender.data.remote.api.RecommenderApi
import com.podcast.recommender.data.repository.PodcastRepositoryImpl
import com.podcast.recommender.domain.repository.PodcastRepository
import com.podcast.recommender.domain.usecase.CheckBackendUseCase
import com.podcast.recommender.domain.usecase.GetRecommendationsUseCase
import com.podcast.recommender.domain.usecase.GetTrendingUseCase
import com.podcast.recommender.domain.usecase.SearchPodcastsUseCase
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object AppModule {

    private val okHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(15, TimeUnit.SECONDS)
        .addInterceptor(HttpLoggingInterceptor().apply {
            level = HttpLoggingInterceptor.Level.BODY
        })
        .build()

    private val iTunesApi: ITunesApi by lazy {
        Retrofit.Builder()
            .baseUrl("https://itunes.apple.com/")
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ITunesApi::class.java)
    }

    private val recommenderApi: RecommenderApi by lazy {
        Retrofit.Builder()
            .baseUrl("http://10.0.2.2:8000/")
            .client(okHttpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(RecommenderApi::class.java)
    }

    private val repository: PodcastRepository by lazy {
        PodcastRepositoryImpl(iTunesApi, recommenderApi)
    }

    val searchPodcastsUseCase by lazy { SearchPodcastsUseCase(repository) }
    val getTrendingUseCase by lazy { GetTrendingUseCase(repository) }
    val getRecommendationsUseCase by lazy { GetRecommendationsUseCase(repository) }
    val checkBackendUseCase by lazy { CheckBackendUseCase(repository) }
}
