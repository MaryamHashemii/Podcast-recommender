package com.podcast.recommender.presentation.recommendations

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.podcast.recommender.domain.model.Podcast
import com.podcast.recommender.domain.usecase.CheckBackendUseCase
import com.podcast.recommender.domain.usecase.GetRecommendationsUseCase
import com.podcast.recommender.domain.usecase.SearchPodcastsUseCase
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class RecommendationsViewModel(
    private val getRecommendationsUseCase: GetRecommendationsUseCase,
    private val checkBackendUseCase: CheckBackendUseCase,
    private val searchPodcastsUseCase: SearchPodcastsUseCase
) : ViewModel() {

    private val _state = MutableStateFlow(RecommendationsState())
    val state: StateFlow<RecommendationsState> = _state

    init {
        checkBackend()
    }

    fun loadRecommendations(userId: Int = _state.value.userId, method: String = _state.value.method) {
        viewModelScope.launch {
            _state.value = _state.value.copy(
                isLoading = true, error = null, userId = userId, method = method
            )

            getRecommendationsUseCase(userId, method)
                .onSuccess { recs ->
                    _state.value = _state.value.copy(
                        recommendations = recs,
                        isLoading = false
                    )
                    enrichWithItunes(recs.mapNotNull { it.title })
                }
                .onFailure {
                    _state.value = _state.value.copy(
                        isLoading = false,
                        error = "Backend not reachable. Start it with: uvicorn src.api.main:app --reload"
                    )
                }
        }
    }

    private fun enrichWithItunes(titles: List<String>) {
        viewModelScope.launch {
            val results = titles.map { title ->
                async {
                    searchPodcastsUseCase(title).getOrNull()?.firstOrNull()
                }
            }.awaitAll().filterNotNull()

            _state.value = _state.value.copy(enrichedPodcasts = results)
        }
    }

    private fun checkBackend() {
        viewModelScope.launch {
            val available = checkBackendUseCase()
            _state.value = _state.value.copy(backendAvailable = available)
        }
    }
}
