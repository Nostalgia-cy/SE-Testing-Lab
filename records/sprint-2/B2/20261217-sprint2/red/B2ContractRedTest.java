package com.sconnect.server.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.Test;

import java.net.InetSocketAddress;
import java.net.URI;
import java.nio.charset.StandardCharsets;

import static org.junit.jupiter.api.Assertions.assertEquals;

class B2ContractRedTest {
    @Test
    void validLoadFactorMustBeAcceptedAndForwarded() throws Exception {
        var mapper = new ObjectMapper();
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        var sent = new java.util.concurrent.atomic.AtomicReference<String>();
        server.createContext("/simulate", exchange -> {
            try (exchange) {
                sent.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                byte[] body = ("{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true,"
                        + "\"buses\":[{\"id\":\"BUS-SLACK\",\"voltagePu\":1.0},"
                        + "{\"id\":\"BUS-LOAD\",\"voltagePu\":0.95}],"
                        + "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":40.0}]}").getBytes(StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(200, body.length);
                exchange.getResponseBody().write(body);
            }
        });
        server.start();
        try {
            var controller = new SimulationController(mapper,
                    URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/simulate"), 1000, 2000);
            var actual = controller.handle("{\"caseId\":\"two-bus-20kv-v1\",\"loadFactor\":1.5}".getBytes(StandardCharsets.UTF_8));
            assertEquals(200, actual.getStatusCode().value(), String.valueOf(actual.getBody()));
            assertEquals("{\"caseId\":\"two-bus-20kv-v1\",\"loadFactor\":1.5}", sent.get());
        } finally {
            server.stop(0);
        }
    }
}
