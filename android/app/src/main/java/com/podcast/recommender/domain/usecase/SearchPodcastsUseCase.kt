package com.podcast.recommender.domain.usecase

import com.podcast.recommender.domain.model.Podcast
import com.podcast.recommender.domain.repository.PodcastRepository

class SearchPodcastsUseCase(private val repository: PodcastRepository) {
    suspend operator fun invoke(query: String): Result<List<Podcast>> {
        return try {
            Result.success(repository.searchPodcasts(query))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
