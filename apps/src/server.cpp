// A tiny server: / gives a random value, /sum adds up its data, /add adds one item and gives the count.
#include <arpa/inet.h>
#include <cstdio>
#include <cstring>
#include <map>
#include <random>
#include <string>
#include <sys/socket.h>
#include <unistd.h>

static std::mt19937_64 gen{std::random_device{}()};
static std::map<int, long> data;

static std::string answer(const char *path) {
    char out[64];
    if (!strncmp(path, "/sum ", 5)) {
        long s = 0;
        for (auto &[k, v] : data) s += k ^ v;
        snprintf(out, sizeof out, "%zu:%ld\n", data.size(), s);
    } else if (!strncmp(path, "/add ", 5)) {
        data[data.size() + 1] = 1;
        snprintf(out, sizeof out, "%zu\n", data.size());
    } else {
        unsigned long long a = gen(), b = gen();
        snprintf(out, sizeof out, "%016llx%016llx\n", a, b);
    }
    return out;
}

int main() {
    for (int i = 1; i <= 2000; i++) data[i] = i * 7;
    int s = socket(AF_INET, SOCK_STREAM, 0), on = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &on, sizeof on);
    sockaddr_in a{};
    a.sin_family = AF_INET;
    a.sin_port = htons(3000);
    if (bind(s, (sockaddr *)&a, sizeof a) || listen(s, 16)) return 1;
    for (;;) {
        int c = accept(s, nullptr, nullptr);
        if (c < 0) continue;
        char in[2048] = {};
        if (read(c, in, sizeof in - 1) > 4) {
            std::string body = answer(in + 4);
            std::string all = "HTTP/1.0 200 OK\r\nContent-Length: " + std::to_string(body.size()) + "\r\n\r\n" + body;
            (void)!write(c, all.data(), all.size());
        }
        close(c);
    }
}
