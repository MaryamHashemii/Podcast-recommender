package com.podcast.recommender.presentation.search

import com.podcast.recommender.domain.model.Podcast

data class SearchState(
    val query: String = "",
    val results: List<Podcast> = emptyList(),
    val isLoading: Boolean = false,
    val error: String? = null
)
