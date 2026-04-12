package com.podcast.recommender.data.remote.api

import com.podcast.recommender.data.remote.dto.RecommendationRequestDto
import com.podcast.recommender.data.remote.dto.RecommendationResponseDto
import com.podcast.recommender.data.remote.dto.SimilarRequestDto
import com.podcast.recommender.data.remote.dto.SimilarResponseDto
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

interface RecommenderApi {

    @POST("recommend")
    suspend fun getRecommendations(@Body request: RecommendationRequestDto): RecommendationResponseDto

    @POST("similar")
    suspend fun getSimilarPodcasts(@Body request: SimilarRequestDto): SimilarResponseDto

    @GET("health")
    suspend fun healthCheck(): Map<String, Any>
}
