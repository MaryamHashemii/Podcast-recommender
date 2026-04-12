package com.podcast.recommender.domain.model

data class Recommendation(
    val podcastId: Int,
    val title: String?,
    val genre: String?,
    val score: Double?
)
