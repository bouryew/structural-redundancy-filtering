# Standalone C++ Cascade — no ROS deps, tests against Python reference
CXX      = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -Wno-unused-parameter

SRC = panda_fk.cpp csv_loader.cpp cascade.cpp test_main.cpp
OBJ = $(SRC:.cpp=.o)
BIN = test_cascade

all: $(BIN)

$(BIN): $(OBJ)
	$(CXX) $(CXXFLAGS) $(OBJ) -o $(BIN)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJ) $(BIN)

test: $(BIN)
	./$(BIN)
