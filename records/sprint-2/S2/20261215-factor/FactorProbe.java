import com.sconnect.server.service.simulation.SimulationClient;
import java.net.URI;
import java.time.Duration;

public class FactorProbe {
    public static void main(String[] args) throws Exception {
        var client = new SimulationClient(URI.create(args[0]), Duration.ofSeconds(2), Duration.ofSeconds(5));
        for (int i = 1; i < args.length; i++) {
            var response = client.run(args[i]);
            System.out.println(response.statusCode() + " " + response.body().strip());
        }
    }
}
