package com.podcast.recommender.data.remote.dto

import com.podcast.recommender.domain.model.Recommendation

data class RecommendationRequestDto(
    val user_id: Int,
    val n_recommendations: Int = 10,
    val method: String = "hybrid"
)

data class RecommendationResponseDto(
    val user_id: Int,
    val method: String,
    val recommendations: List<RecommendationDto>
)

data class RecommendationDto(
    val podcast_id: Int,
    val title: String?,
    val genre: String?,
    val similarity_score: Double?,
    val predicted_score: Double?,
    val hybrid_score: Double?,
    val content_score: Double?,
    val collab_score: Double?
)

data class SimilarRequestDto(
    val podcast_id: Int,
    val n: Int = 5
)

data class SimilarResponseDto(
    val podcast_id: Int,
    val similar_podcasts: List<RecommendationDto>
)

fun RecommendationDto.toDomain() = Recommendation(
    podcastId = podcast_id,
    title = title,
    genre = genre,
    score = hybrid_score ?: similarity_score ?: predicted_score
)
