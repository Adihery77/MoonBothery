package com.moonbot.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject

data class PairPrice(val symbol: String, val price: String)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { MoonBotheryScreen() } }
    }
}

@Composable
fun MoonBotheryScreen() {
    var backend by remember { mutableStateOf(Api.baseUrl) }
    var token by remember { mutableStateOf("") }
    var symbol by remember { mutableStateOf("BTCUSDT") }
    var output by remember { mutableStateOf("Hubungkan backend untuk memuat harga dan sinyal.") }
    var prices by remember { mutableStateOf(listOf<PairPrice>()) }
    var connected by remember { mutableStateOf(false) }
    var running by remember { mutableStateOf(false) }
    var config by remember { mutableStateOf("Mode DEMO • Fixed Margin • 5x") }
    val scope = rememberCoroutineScope()

    suspend fun refresh() {
        Api.baseUrl = backend
        Api.appToken = token
        try {
            val health = Api.get("health")
            connected = health.contains("\"ok\":true")
            val cfg = JSONObject(Api.get("api/config"))
            config = "Mode ${cfg.optString("mode").uppercase()} • Margin tetap ${cfg.optString("fixed_margin_usdt")} USDT • ${cfg.optInt("leverage")}x"
            val arr = JSONArray(Api.get("api/prices"))
            prices = (0 until minOf(arr.length(), 80)).map { i ->
                val item = arr.getJSONObject(i)
                PairPrice(item.optString("symbol"), item.optString("price"))
            }
            output = "Backend terhubung. ${prices.size} pair dimuat."
        } catch (e: Exception) {
            connected = false
            output = "Belum terhubung: ${e.message}"
        }
    }

    LaunchedEffect(Unit) {
        while (true) {
            if (backend.isNotBlank()) refresh()
            delay(5000)
        }
    }

    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("MOONBOTHERY", style = MaterialTheme.typography.headlineMedium)
        Text("BINANCE USDⓈ-M FUTURES • SCALPING")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            AssistChip(onClick = {}, label = { Text(if (connected) "BACKEND ONLINE" else "BACKEND OFFLINE") })
            AssistChip(onClick = {}, label = { Text("DEMO • AUTO OFF") })
        }
        Text(config, style = MaterialTheme.typography.bodyMedium)
        OutlinedTextField(value = backend, onValueChange = { backend = it }, label = { Text("Alamat backend") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value = token, onValueChange = { token = it }, label = { Text("Token aplikasi backend (jika diatur)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { scope.launch { refresh() } }) { Text("Hubungkan / Refresh") }
            OutlinedButton(onClick = { scope.launch { try { output = Api.post("api/bot/stop"); running = false } catch (e: Exception) { output = e.message ?: "Gagal menghentikan" } } }) { Text("STOP") }
        }
        OutlinedTextField(value = symbol, onValueChange = { symbol = it.uppercase() }, label = { Text("Pair untuk analisis") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { scope.launch { try { output = Api.get("api/signal/$symbol") } catch (e: Exception) { output = e.message ?: "Gagal" } } }) { Text("Analisis Sinyal") }
            OutlinedButton(onClick = { scope.launch { try { output = Api.post("api/bot/start?symbol=$symbol"); running = true } catch (e: Exception) { output = e.message ?: "Gagal" } } }) { Text("Mulai Pantau") }
        }
        Text(if (running) "Pemantauan sinyal aktif" else "Pemantauan sinyal tidak aktif")
        Text("Hasil / status", style = MaterialTheme.typography.titleMedium)
        Text(output, style = MaterialTheme.typography.bodySmall)
        Divider()
        Text("Harga Futures USDT • refresh 5 detik", style = MaterialTheme.typography.titleMedium)
        LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            items(prices, key = { it.symbol }) { item ->
                Row(Modifier.fillMaxWidth().clickable { symbol = item.symbol }, horizontalArrangement = Arrangement.SpaceBetween) {
                    Text(item.symbol)
                    Text(item.price)
                }
                Divider()
            }
        }
        Text("Auto Trading LIVE belum diaktifkan. Gunakan Demo sampai proteksi order diuji.", style = MaterialTheme.typography.bodySmall)
    }
}
