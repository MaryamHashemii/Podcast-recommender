package com.podcast.recommender.domain.model

data class Podcast(
    val id: String,
    val title: String,
    val author: String,
    val artworkUrl: String?,
    val genre: String,
    val episodeCount: Int,
    val score: Double?,
    val feedUrl: String?
)
