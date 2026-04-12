package com.podcast.recommender.presentation.recommendations

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.podcast.recommender.presentation.components.PodcastListItem
import com.podcast.recommender.presentation.components.SectionHeader

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RecommendationsScreen(viewModel: RecommendationsViewModel) {
    val state by viewModel.state.collectAsState()
    val methods = listOf("hybrid", "content", "collaborative")

    Column(modifier = Modifier.fillMaxSize()) {
        SectionHeader("Recommendations")

        LazyRow(
            contentPadding = PaddingValues(horizontal = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(methods.size) { i ->
                FilterChip(
                    selected = state.method == methods[i],
                    onClick = { viewModel.loadRecommendations(state.userId, methods[i]) },
                    label = { Text(methods[i].replaceFirstChar { it.uppercase() }) },
                    shape = RoundedCornerShape(20.dp)
                )
            }
        }

        Spacer(Modifier.height(8.dp))

        Row(
            modifier = Modifier.padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            var userIdText by remember { mutableStateOf(state.userId.toString()) }

            OutlinedTextField(
                value = userIdText,
                onValueChange = { userIdText = it },
                label = { Text("User ID") },
                modifier = Modifier.width(120.dp),
                singleLine = true
            )
            Spacer(Modifier.width(12.dp))
            Button(
                onClick = {
                    val uid = userIdText.toIntOrNull() ?: return@Button
                    viewModel.loadRecommendations(uid, state.method)
                }
            ) {
                Icon(Icons.Default.Refresh, contentDescription = null)
                Spacer(Modifier.width(4.dp))
                Text("Get Recs")
            }
        }

        Spacer(Modifier.height(12.dp))

        when {
            state.isLoading -> {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            state.error != null -> {
                Box(
                    Modifier.fillMaxSize().padding(32.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Card(
                        colors = CardDefaults.cardColors(
                            containerColor = MaterialTheme.colorScheme.errorContainer
                        )
                    ) {
                        Column(Modifier.padding(20.dp)) {
                            Text(
                                "Backend not connected",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.Bold
                            )
                            Spacer(Modifier.height(8.dp))
                            Text(state.error ?: "", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
            state.recommendations.isEmpty() && !state.backendAvailable -> {
                Box(
                    Modifier.fillMaxSize().padding(32.dp),
                    contentAlignment = Alignment.Center
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(
                            "Start the backend first",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold
                        )
                        Spacer(Modifier.height(8.dp))
                        Text(
                            "Run: uvicorn src.api.main:app --reload",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.6f)
                        )
                        Spacer(Modifier.height(16.dp))
                        Button(onClick = { viewModel.loadRecommendations() }) {
                            Text("Try connecting")
                        }
                    }
                }
            }
            else -> {
                LazyColumn {
                    if (state.enrichedPodcasts.isNotEmpty()) {
                        items(state.enrichedPodcasts) { podcast ->
                            PodcastListItem(podcast = podcast)
                        }
                    } else {
                        items(state.recommendations) { rec ->
                            Card(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(horizontal = 16.dp, vertical = 4.dp),
                                colors = CardDefaults.cardColors(
                                    containerColor = MaterialTheme.colorScheme.surface
                                )
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            text = rec.title ?: "Podcast #${rec.podcastId}",
                                            style = MaterialTheme.typography.bodyLarge,
                                            fontWeight = FontWeight.Medium
                                        )
                                        rec.genre?.let {
                                            Text(
                                                text = it,
                                                style = MaterialTheme.typography.bodySmall,
                                                color = MaterialTheme.colorScheme.primary
                                            )
                                        }
                                    }
                                    rec.score?.let {
                                        Text(
                                            text = "%.3f".format(it),
                                            style = MaterialTheme.typography.labelLarge,
                                            color = MaterialTheme.colorScheme.secondary
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
