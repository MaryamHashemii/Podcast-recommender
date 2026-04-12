package com.podcast.recommender.presentation.recommendations

import com.podcast.recommender.domain.model.Recommendation

data class RecommendationsState(
    val recommendations: List<Recommendation> = emptyList(),
    val method: String = "hybrid",
    val userId: Int = 42,
    val isLoading: Boolean = false,
    val backendAvailable: Boolean = false,
    val error: String? = null
)
