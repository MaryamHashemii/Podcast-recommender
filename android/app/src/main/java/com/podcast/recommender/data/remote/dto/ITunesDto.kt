package com.podcast.recommender.data.remote.dto

import com.podcast.recommender.domain.model.Podcast

data class ITunesSearchResponse(
    val resultCount: Int,
    val results: List<ITunesPodcastDto>
)

data class ITunesPodcastDto(
    val trackId: Long,
    val trackName: String,
    val artistName: String,
    val artworkUrl100: String?,
    val artworkUrl600: String?,
    val genres: List<String>,
    val primaryGenreName: String?,
    val feedUrl: String?,
    val trackCount: Int,
    val releaseDate: String?,
    val collectionViewUrl: String?
)

fun ITunesPodcastDto.toDomain() = Podcast(
    id = trackId.toString(),
    title = trackName,
    author = artistName,
    artworkUrl = artworkUrl600 ?: artworkUrl100,
    genre = primaryGenreName ?: genres.firstOrNull() ?: "Podcast",
    episodeCount = trackCount,
    score = null,
    feedUrl = feedUrl
)
