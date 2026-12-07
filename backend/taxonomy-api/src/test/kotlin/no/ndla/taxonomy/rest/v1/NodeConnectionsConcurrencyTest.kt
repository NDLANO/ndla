/*
 * Part of NDLA taxonomy-api
 * Copyright (C) 2026 NDLA
 *
 * See LICENSE
 */

package no.ndla.taxonomy.rest.v1

import java.net.URI
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import no.ndla.taxonomy.domain.Builder
import no.ndla.taxonomy.domain.NodeType
import no.ndla.taxonomy.repositories.NodeConnectionRepository
import no.ndla.taxonomy.repositories.NodeRepository
import no.ndla.taxonomy.service.AbstractIntegrationTest
import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertNull
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.BeforeEach
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.extension.ExtendWith
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.test.context.ActiveProfiles
import org.springframework.test.context.junit.jupiter.SpringExtension
import org.springframework.test.web.servlet.MockMvc
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete
import org.springframework.test.web.servlet.setup.MockMvcBuilders.webAppContextSetup
import org.springframework.transaction.PlatformTransactionManager
import org.springframework.transaction.support.TransactionTemplate
import org.springframework.web.context.WebApplicationContext

@SpringBootTest
@ExtendWith(SpringExtension::class)
@ActiveProfiles("junit")
class NodeConnectionsConcurrencyTest : AbstractIntegrationTest() {
  @Autowired private lateinit var nodeRepository: NodeRepository

  @Autowired private lateinit var nodeConnectionRepository: NodeConnectionRepository

  @Autowired private lateinit var builder: Builder

  @Autowired private lateinit var transactionManager: PlatformTransactionManager

  @Autowired private lateinit var webApplicationContext: WebApplicationContext

  private lateinit var transactionTemplate: TransactionTemplate
  private lateinit var mockMvc: MockMvc

  @BeforeEach
  fun setUp() {
    transactionTemplate = TransactionTemplate(transactionManager)
    mockMvc = webAppContextSetup(webApplicationContext).build()
    transactionTemplate.executeWithoutResult {
      nodeConnectionRepository.deleteAllAndFlush()
      nodeRepository.deleteAllAndFlush()
    }
  }

  @Test
  fun concurrent_deletes_of_same_connection_should_give_one_no_content_and_one_not_found() {
    val connectionId =
        transactionTemplate.execute {
          builder.node(NodeType.TOPIC) { node ->
            node.name("Topic").publicId("urn:topic:1").resource { resource ->
              resource.name("Resource").publicId("urn:resource:1")
            }
          }
          nodeConnectionRepository.findAll().single().publicId
        }

    val rowLocked = CountDownLatch(1)
    val releaseRowLock = CountDownLatch(1)

    Executors.newFixedThreadPool(3).use { executor ->
      // Holds the row so both deletes are in flight at the same time before either can proceed
      val lockHolder =
          executor.submit {
            transactionTemplate.executeWithoutResult {
              entityManager
                  .createNativeQuery(
                      "SELECT id FROM node_connection WHERE public_id = :publicId FOR UPDATE")
                  .setParameter("publicId", connectionId.toString())
                  .singleResult
              rowLocked.countDown()
              await(releaseRowLock)
            }
          }
      await(rowLocked)

      val deletes = List(2) { executor.submit<Int> { deleteConnection(connectionId) } }

      awaitLockWaiters(2)
      releaseRowLock.countDown()

      lockHolder.get(10, TimeUnit.SECONDS)
      val statuses = deletes.map { it.get(10, TimeUnit.SECONDS) }.sorted()
      assertEquals(listOf(204, 404), statuses)
    }

    assertNull(
        transactionTemplate.execute { nodeConnectionRepository.findByPublicId(connectionId) })
  }

  private fun deleteConnection(id: URI): Int =
      try {
        mockMvc.perform(delete("/v1/node-connections/$id")).andReturn().response.status
      } catch (_: Exception) {
        500
      }

  private fun awaitLockWaiters(count: Int) {
    val deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(10)
    while (lockWaiters() < count) {
      assertTrue(
          System.nanoTime() < deadline,
          "Timed out waiting for $count transactions to block on a lock")
      Thread.sleep(10)
    }
  }

  private fun lockWaiters(): Int =
      transactionTemplate.execute {
        (entityManager
                .createNativeQuery(
                    "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() AND wait_event_type = 'Lock'")
                .singleResult as Number)
            .toInt()
      }

  private fun await(latch: CountDownLatch) {
    assertTrue(latch.await(10, TimeUnit.SECONDS))
  }
}
