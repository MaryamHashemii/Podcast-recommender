package com.podcast.recommender.data.remote.api

import com.podcast.recommender.data.remote.dto.ITunesSearchResponse
import retrofit2.http.GET
import retrofit2.http.Query

interface ITunesApi {

    @GET("search")
    suspend fun searchPodcasts(
        @Query("term") term: String,
        @Query("media") media: String = "podcast",
        @Query("limit") limit: Int = 30
    ): ITunesSearchResponse

    @GET("search")
    suspend fun getPodcastsByGenre(
        @Query("term") genre: String,
        @Query("media") media: String = "podcast",
        @Query("limit") limit: Int = 20
    ): ITunesSearchResponse
}
