package com.podcast.recommender

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Recommend
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import com.podcast.recommender.di.AppModule
import com.podcast.recommender.presentation.browse.BrowseScreen
import com.podcast.recommender.presentation.browse.BrowseViewModel
import com.podcast.recommender.presentation.recommendations.RecommendationsScreen
import com.podcast.recommender.presentation.recommendations.RecommendationsViewModel
import com.podcast.recommender.presentation.search.SearchScreen
import com.podcast.recommender.presentation.search.SearchViewModel
import com.podcast.recommender.presentation.theme.PodcastRecommenderTheme

class MainActivity : ComponentActivity() {

    private val browseViewModel by lazy { BrowseViewModel(AppModule.getTrendingUseCase) }
    private val searchViewModel by lazy { SearchViewModel(AppModule.searchPodcastsUseCase) }
    private val recommendationsViewModel by lazy {
        RecommendationsViewModel(
            AppModule.getRecommendationsUseCase,
            AppModule.checkBackendUseCase,
            AppModule.searchPodcastsUseCase
        )
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        setContent {
            PodcastRecommenderTheme {
                PodcastApp(browseViewModel, searchViewModel, recommendationsViewModel)
            }
        }
    }
}

@Composable
fun PodcastApp(
    browseViewModel: BrowseViewModel,
    searchViewModel: SearchViewModel,
    recommendationsViewModel: RecommendationsViewModel
) {
    var selectedTab by remember { mutableIntStateOf(0) }

    val tabs = listOf(
        Triple("Browse", Icons.Default.Home, "Browse podcasts"),
        Triple("Search", Icons.Default.Search, "Search podcasts"),
        Triple("For You", Icons.Default.Recommend, "Recommendations"),
    )

    Scaffold(
        bottomBar = {
            NavigationBar {
                tabs.forEachIndexed { index, (title, icon, description) ->
                    NavigationBarItem(
                        selected = selectedTab == index,
                        onClick = { selectedTab = index },
                        icon = { Icon(icon, contentDescription = description) },
                        label = { Text(title) }
                    )
                }
            }
        }
    ) { padding ->
        Box(modifier = Modifier.padding(padding)) {
            when (selectedTab) {
                0 -> BrowseScreen(browseViewModel)
                1 -> SearchScreen(searchViewModel)
                2 -> RecommendationsScreen(recommendationsViewModel)
            }
        }
    }
}
