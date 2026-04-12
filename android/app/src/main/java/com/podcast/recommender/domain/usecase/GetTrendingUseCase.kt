package com.podcast.recommender.domain.usecase

import com.podcast.recommender.domain.model.Podcast
import com.podcast.recommender.domain.repository.PodcastRepository

class GetTrendingUseCase(private val repository: PodcastRepository) {
    suspend operator fun invoke(genre: String = "podcast"): Result<List<Podcast>> {
        return try {
            Result.success(repository.getTrending(genre))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
