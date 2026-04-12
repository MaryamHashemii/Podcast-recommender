package com.podcast.recommender.domain.repository

import com.podcast.recommender.domain.model.Podcast
import com.podcast.recommender.domain.model.Recommendation

interface PodcastRepository {
    suspend fun searchPodcasts(query: String): List<Podcast>
    suspend fun getTrending(genre: String = "podcast"): List<Podcast>
    suspend fun getRecommendations(userId: Int, method: String): List<Recommendation>
    suspend fun getSimilarPodcasts(podcastId: Int): List<Recommendation>
    suspend fun isBackendAvailable(): Boolean
}
