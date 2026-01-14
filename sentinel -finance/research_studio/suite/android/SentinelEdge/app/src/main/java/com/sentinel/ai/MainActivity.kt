package com.sentinel.ai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import kotlinx.coroutines.Dispatchers

class MainActivity : ComponentActivity() {
    private lateinit var llmEngine: LLMEngine
    private lateinit var orchestrator: SentinelOrchestrator

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        llmEngine = LLMEngine(this)
        // llmEngine.initModel() // model needs to be sideloaded and loaded safely

        val researchMonitor = com.sentinel.ai.research.ResearchMonitor(this)
        orchestrator = SentinelOrchestrator(llmEngine, researchMonitor)

        setContent {
            MaterialTheme {
                Column {
                    SentinelScreen(orchestrator)
                    Spacer(modifier = Modifier.height(12.dp))
                    ResearchDashboard(orchestrator, researchMonitor)
                }
            }
        }
    }
}

@Composable
fun SentinelScreen(orchestrator: SentinelOrchestrator) {
    var query by remember { mutableStateOf("") }
    var logs by remember { mutableStateOf(listOf<String>()) }
    var isRunning by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()

    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Text("🛡️ Sentinel Edge", style = MaterialTheme.typography.headlineMedium)
        Text("Status: 🟢 Offline | 🔒 Secure", color = Color.Green)

        Spacer(modifier = Modifier.height(16.dp))

        LazyColumn(modifier = Modifier.weight(1f).background(Color(0xFF121212)).padding(8.dp)) {
            items(logs) { log ->
                Text(text = log, modifier = Modifier.padding(4.dp), color = Color.White)
                Divider(color = Color.LightGray)
            }
        }

        Row {
            OutlinedTextField(value = query, onValueChange = { query = it }, modifier = Modifier.weight(1f), placeholder = { Text("Ask about Tyrell Corp...") })
            Spacer(modifier = Modifier.width(8.dp))
            Button(enabled = !isRunning, onClick = {
                isRunning = true
                logs = emptyList()
                scope.launch {
                    val finalResult = orchestrator.runOrchestration(query) { update ->
                        logs = logs + update
                    }
                    logs = logs + "✅ FINAL ANSWER: $finalResult"
                    isRunning = false
                }
            }) {
                Text(if (isRunning) "Analyzing..." else "Run")
            }
        }

        if (logs.isNotEmpty()) {
            Text("Metric: Trace Depth = ${logs.size} steps", style = MaterialTheme.typography.bodySmall, color = Color.Gray)
        }
    }
}

@Composable
fun ResearchDashboard(orchestrator: SentinelOrchestrator, monitor: com.sentinel.ai.research.ResearchMonitor) {
    var status by remember { mutableStateOf("Ready") }
    val scope = rememberCoroutineScope()

    Column(modifier = Modifier.fillMaxWidth().padding(8.dp)) {
        Text("🔬 Research Lab Mode", style = MaterialTheme.typography.headlineSmall)
        Spacer(modifier = Modifier.height(8.dp))

        Button(onClick = {
            status = "Running 50-Cycle Stress Test..."
            scope.launch(Dispatchers.IO) {
                val testQueries = listOf(
                    "Analyze Tyrell Corp debt.",
                    "What is the liquidity ratio?",
                    "Summarize risk factors."
                )

                repeat(50) { i ->
                    val q = testQueries.random()
                    orchestrator.runResearchTask(q)
                }

                val path = monitor.exportResultsToCsv()
                status = "✅ Benchmark Complete. CSV Saved: $path"
            }
        }) {
            Text(status)
        }
    }
}
