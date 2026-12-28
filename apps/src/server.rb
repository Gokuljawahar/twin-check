# A tiny server: / gives a random value, /sum adds up its data, /add adds one item and gives the count.
require "socket"
data = (1..2000).to_h { |i| [i, i * 7] }
server = TCPServer.new("0.0.0.0", 3000)
loop do
  client = server.accept
  path = client.gets.to_s.split[1]
  while (line = client.gets) && line != "\r\n"; end
  body = case path
         when "/sum" then "#{data.size}:#{data.sum { |k, v| k ^ v }}\n"
         when "/add" then data[data.size + 1] = 1; "#{data.size}\n"
         else format("%016x%016x\n", Random.rand(2**64), Random.rand(2**64))
         end
  client.write "HTTP/1.0 200 OK\r\nContent-Length: #{body.size}\r\n\r\n#{body}"
  client.close
end
