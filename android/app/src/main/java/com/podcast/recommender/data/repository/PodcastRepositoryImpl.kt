package com.podcast.recommender.data.repository

import com.podcast.recommender.data.remote.api.ITunesApi
import com.podcast.recommender.data.remote.api.RecommenderApi
import com.podcast.recommender.data.remote.dto.RecommendationRequestDto
import com.podcast.recommender.data.remote.dto.SimilarRequestDto
import com.podcast.recommender.data.remote.dto.toDomain
import com.podcast.recommender.domain.model.Podcast
import com.podcast.recommender.domain.model.Recommendation
import com.podcast.recommender.domain.repository.PodcastRepository

class PodcastRepositoryImpl(
    private val iTunesApi: ITunesApi,
    private val recommenderApi: RecommenderApi
) : PodcastRepository {

    override suspend fun searchPodcasts(query: String): List<Podcast> {
        return iTunesApi.searchPodcasts(query).results.map { it.toDomain() }
    }

    override suspend fun getTrending(genre: String): List<Podcast> {
        return iTunesApi.getPodcastsByGenre(genre).results.map { it.toDomain() }
    }

    override suspend fun getRecommendations(userId: Int, method: String): List<Recommendation> {
        val response = recommenderApi.getRecommendations(
            RecommendationRequestDto(user_id = userId, method = method)
        )
        return response.recommendations.map { it.toDomain() }
    }

    override suspend fun getSimilarPodcasts(podcastId: Int): List<Recommendation> {
        val response = recommenderApi.getSimilarPodcasts(
            SimilarRequestDto(podcast_id = podcastId)
        )
        return response.similar_podcasts.map { it.toDomain() }
    }

    override suspend fun isBackendAvailable(): Boolean {
        return try {
            recommenderApi.healthCheck()
            true
        } catch (e: Exception) {
            false
        }
    }
}
