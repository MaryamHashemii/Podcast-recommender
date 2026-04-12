package com.podcast.recommender.presentation.recommendations

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.podcast.recommender.domain.usecase.CheckBackendUseCase
import com.podcast.recommender.domain.usecase.GetRecommendationsUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class RecommendationsViewModel(
    private val getRecommendationsUseCase: GetRecommendationsUseCase,
    private val checkBackendUseCase: CheckBackendUseCase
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
                }
                .onFailure {
                    _state.value = _state.value.copy(
                        isLoading = false,
                        error = "Backend not reachable. Start it with: uvicorn src.api.main:app --reload"
                    )
                }
        }
    }

    private fun checkBackend() {
        viewModelScope.launch {
            val available = checkBackendUseCase()
            _state.value = _state.value.copy(backendAvailable = available)
        }
    }
}
