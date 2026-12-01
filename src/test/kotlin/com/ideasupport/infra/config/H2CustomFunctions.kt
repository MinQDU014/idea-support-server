package com.ideasupport.infra.config

import com.fasterxml.jackson.databind.JsonNode
import com.fasterxml.jackson.databind.ObjectMapper

object H2CustomFunctions {
	private val objectMapper = ObjectMapper()

	@JvmStatic
	fun jsonExtract(
		json: String,
		path: String,
	): String? {
		// JSON Path를 JSON Pointer로 변환
		val jsonPointer = path.replace("$", "").replace(".", "/")
		val rootNode: JsonNode = objectMapper.readTree(json)
		val resultNode: JsonNode? = rootNode.at(jsonPointer)
		return resultNode?.toString()
	}

	// MySQL 의 GET_LOCK, RELEASE_LOCK 대신 쓴다. 테스트는 한 프로세스에서 돌기 때문에 항상 성공으로 돌려준다.
	@JvmStatic
	fun getLock(
		name: String?,
		timeout: Int,
	): Int = 1

	@JvmStatic
	fun releaseLock(name: String?): Int = 1
}
