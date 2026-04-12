package com.podcast.recommender.domain.usecase

import com.podcast.recommender.domain.model.Recommendation
import com.podcast.recommender.domain.repository.PodcastRepository

class GetRecommendationsUseCase(private val repository: PodcastRepository) {
    suspend operator fun invoke(userId: Int, method: String = "hybrid"): Result<List<Recommendation>> {
        return try {
            Result.success(repository.getRecommendations(userId, method))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
