CXX = g++
CXXFLAGS = -O3 -march=native -ffast-math -std=c++17 -Wall

all: dist_kds

dist_kds: dist_kds.cpp
	$(CXX) $(CXXFLAGS) -o dist_kds dist_kds.cpp

clean:
	rm -f dist_kds
