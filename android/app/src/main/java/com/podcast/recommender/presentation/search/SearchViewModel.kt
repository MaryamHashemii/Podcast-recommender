package com.podcast.recommender.presentation.search

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.podcast.recommender.domain.usecase.SearchPodcastsUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class SearchViewModel(
    private val searchPodcastsUseCase: SearchPodcastsUseCase
) : ViewModel() {

    private val _state = MutableStateFlow(SearchState())
    val state: StateFlow<SearchState> = _state

    fun onQueryChanged(query: String) {
        _state.value = _state.value.copy(query = query)
        if (query.length < 2) return

        viewModelScope.launch {
            _state.value = _state.value.copy(isLoading = true, error = null)

            searchPodcastsUseCase(query)
                .onSuccess { results ->
                    _state.value = _state.value.copy(results = results, isLoading = false)
                }
                .onFailure { e ->
                    _state.value = _state.value.copy(isLoading = false, error = e.message)
                }
        }
    }
}
