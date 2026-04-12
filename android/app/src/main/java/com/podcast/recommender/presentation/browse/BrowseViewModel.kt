package com.podcast.recommender.presentation.browse

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.podcast.recommender.domain.usecase.GetTrendingUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class BrowseViewModel(
    private val getTrendingUseCase: GetTrendingUseCase
) : ViewModel() {

    private val _state = MutableStateFlow(BrowseState())
    val state: StateFlow<BrowseState> = _state

    init {
        loadHome()
    }

    fun loadHome() {
        viewModelScope.launch {
            _state.value = _state.value.copy(isLoading = true, error = null)

            val trending = getTrendingUseCase()
            val tech = getTrendingUseCase("technology")
            val comedy = getTrendingUseCase("comedy")
            val trueCrime = getTrendingUseCase("true crime")

            if (trending.isSuccess) {
                _state.value = BrowseState(
                    trending = trending.getOrDefault(emptyList()),
                    categories = mapOf(
                        "Technology" to tech.getOrDefault(emptyList()),
                        "Comedy" to comedy.getOrDefault(emptyList()),
                        "True Crime" to trueCrime.getOrDefault(emptyList()),
                    )
                )
            } else {
                _state.value = _state.value.copy(
                    isLoading = false,
                    error = trending.exceptionOrNull()?.message
                )
            }
        }
    }
}
