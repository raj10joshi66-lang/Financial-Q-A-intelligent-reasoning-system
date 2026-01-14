package com.sentinel.ai

import kotlinx.coroutines.delay
import android.os.SystemClock
import kotlin.math.abs

enum class AgentType { SUPERVISOR, RESEARCHER, ANALYST, FINISHED }

data class AgentState(
    val query: String,
    val history: MutableList<String> = mutableListOf(),
    val traceDepth: Int = 0
)

class SentinelOrchestrator(private val llmEngine: LLMEngine, private val monitor: com.sentinel.ai.research.ResearchMonitor? = null) {

    suspend fun runOrchestration(userQuery: String, onUpdate: (String) -> Unit): String {
        var currentState = AgentState(userQuery)
        var nextAgent = AgentType.SUPERVISOR

        onUpdate("🚀 Sentinel System Started (Edge Mode)")

        while (nextAgent != AgentType.FINISHED && currentState.traceDepth < 5) {
            delay(800)

            when (nextAgent) {
                AgentType.SUPERVISOR -> {
                    onUpdate("👮 Supervisor: Assessing Task...")
                    nextAgent = if (currentState.history.isEmpty()) {
                        AgentType.RESEARCHER
                    } else if (currentState.history.last().startsWith("EVIDENCE")) {
                        AgentType.ANALYST
                    } else {
                        AgentType.FINISHED
                    }
                }

                AgentType.RESEARCHER -> {
                    onUpdate("🔍 Researcher: Scanning Local Vector Store...")
                    val evidence = VectorMemory.search(currentState.query)
                    currentState.history.add(evidence)
                    onUpdate("   -> $evidence")
                    nextAgent = AgentType.SUPERVISOR
                }

                AgentType.ANALYST -> {
                    onUpdate("🧠 Analyst: Reasoning on-device (SLM)...")
                    val context = currentState.history.last()
                    val prompt = """
You are a Financial Analyst. Use this evidence:
$context

Question: ${currentState.query}

Analyze the risk and give a final answer.
""".trimIndent()

                    val analysis = llmEngine.generateResponse(prompt)
                    currentState.history.add("ANALYSIS: $analysis")
                    nextAgent = AgentType.SUPERVISOR
                }

                AgentType.FINISHED -> {}
            }

            currentState = currentState.copy(traceDepth = currentState.traceDepth + 1)
        }

        return currentState.history.lastOrNull { it.startsWith("ANALYSIS") } ?: "Analysis Failed or Incomplete."
    }

    // Research mode: runs a single research task and logs metrics via ResearchMonitor
    suspend fun runResearchTask(query: String): String {
        val startRam = monitor?.getCurrentRamUsage() ?: 0L
        val startBattery = monitor?.getBatteryCurrent() ?: 0L
        val startTime = SystemClock.elapsedRealtime()

        var currentDepth = 0
        var finalAnswer = ""

        // Supervisor
        currentDepth++

        // Researcher
        currentDepth++
        val evidence = VectorMemory.search(query)

        // Analyst
        currentDepth++
        finalAnswer = llmEngine.generateResponse("Evidence: $evidence. Question: $query")

        val latency = SystemClock.elapsedRealtime() - startTime

        monitor?.logMetric(com.sentinel.ai.research.ResearchMetric(
            queryType = "Financial_Analysis",
            latencyMs = latency,
            ramUsedMb = (monitor.getCurrentRamUsage() - startRam),
            batteryDropMicroAmp = kotlin.math.abs(monitor.getBatteryCurrent() - startBattery),
            traceDepth = currentDepth
        ))

        return finalAnswer
    }
}
