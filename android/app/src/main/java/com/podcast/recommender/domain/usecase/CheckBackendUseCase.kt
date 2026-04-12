package com.podcast.recommender.domain.usecase

import com.podcast.recommender.domain.repository.PodcastRepository

class CheckBackendUseCase(private val repository: PodcastRepository) {
    suspend operator fun invoke(): Boolean {
        return repository.isBackendAvailable()
    }
}
