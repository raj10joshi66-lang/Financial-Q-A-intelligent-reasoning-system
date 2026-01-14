package com.sentinel.ai.research

import android.app.ActivityManager
import android.content.Context
import android.os.BatteryManager
import android.os.SystemClock
import java.io.File
import java.io.FileWriter

data class ResearchMetric(
    val queryType: String,
    val latencyMs: Long,
    val ramUsedMb: Long,
    val batteryDropMicroAmp: Long,
    val traceDepth: Int
)

class ResearchMonitor(private val context: Context) {
    private val metricsLog = mutableListOf<ResearchMetric>()

    fun getCurrentRamUsage(): Long {
        val am = context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val mi = ActivityManager.MemoryInfo()
        am.getMemoryInfo(mi)
        return (mi.totalMem - mi.availMem) / (1024 * 1024)
    }

    fun getBatteryCurrent(): Long {
        val bm = context.getSystemService(Context.BATTERY_SERVICE) as BatteryManager
        return bm.getLongProperty(BatteryManager.BATTERY_PROPERTY_CURRENT_NOW)
    }

    fun exportResultsToCsv(): String {
        val file = File(context.getExternalFilesDir(null), "sentinel_benchmarks.csv")
        val writer = FileWriter(file)
        writer.append("QueryType,Latency(ms),RAM(MB),Battery(uA),TraceDepth\n")
        metricsLog.forEach {
            writer.append("${it.queryType},${it.latencyMs},${it.ramUsedMb},${it.batteryDropMicroAmp},${it.traceDepth}\n")
        }
        writer.flush()
        writer.close()
        return file.absolutePath
    }

    fun logMetric(metric: ResearchMetric) {
        metricsLog.add(metric)
    }
}
