package com.sentinel.ai

import android.content.Context
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import java.io.File

data class FinancialDoc(val id: String, val content: String, val tags: List<String>)

data class KnowledgePack(val documents: List<FinancialDoc>)

class VectorMemory(private val context: Context) {

    private var knowledgeBase: List<FinancialDoc> = emptyList()
    private val localFile = File(context.filesDir, "knowledge_base.json")

    init {
        loadData()
    }

    private fun loadData() {
        if (localFile.exists()) {
            val json = localFile.readText()
            val type = object : TypeToken<KnowledgePack>() {}.type
            val pack: KnowledgePack = Gson().fromJson(json, type)
            knowledgeBase = pack.documents
        } else {
            knowledgeBase = listOf(
                FinancialDoc("init", "System initialized. Please sync to download financial data.", listOf("system"))
            )
        }
    }

    fun saveNewData(json: String) {
        localFile.writeText(json)
        loadData()
    }

    fun search(query: String): String {
        val queryLower = query.lowercase()
        val bestMatch = knowledgeBase.maxByOrNull { doc ->
            var score = 0
            if (doc.content.lowercase().contains(queryLower)) score += 5
            doc.tags.forEach { if (queryLower.contains(it)) score += 3 }
            score
        }

        return if (bestMatch != null && bestMatch.content.isNotEmpty() && bestMatch.id != "init") {
             "EVIDENCE [${bestMatch.id}]: ${bestMatch.content}"
        } else {
            "NO RELEVANT DATA. (Try Syncing?)"
        }
    }
}
