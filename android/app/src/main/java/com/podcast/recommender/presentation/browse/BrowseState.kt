package com.podcast.recommender.presentation.browse

import com.podcast.recommender.domain.model.Podcast

data class BrowseState(
    val trending: List<Podcast> = emptyList(),
    val categories: Map<String, List<Podcast>> = emptyMap(),
    val isLoading: Boolean = false,
    val error: String? = null
)
