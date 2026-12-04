#include <sentencepiece_processor.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

struct Tensor { std::vector<uint32_t> shape; std::vector<float> data; };
static uint16_t read_u16(std::istream& in) { uint16_t v; in.read(reinterpret_cast<char*>(&v),2); if(!in) throw std::runtime_error("Unexpected end of weights"); return v; }
static uint32_t read_u32(std::istream& in) { uint32_t v; in.read(reinterpret_cast<char*>(&v),4); if(!in) throw std::runtime_error("Unexpected end of weights"); return v; }
static uint64_t read_u64(std::istream& in) { uint64_t v; in.read(reinterpret_cast<char*>(&v),8); if(!in) throw std::runtime_error("Unexpected end of weights"); return v; }

class Gru {
 public:
  explicit Gru(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    if(!in) throw std::runtime_error("Cannot open weights: "+path);
    char magic[8]; in.read(magic,8);
    if(!in || std::memcmp(magic,"NLPGRU01",8)!=0) throw std::runtime_error("Invalid weights magic");
    if(read_u32(in)!=1) throw std::runtime_error("Unsupported weights version");
    const uint32_t count=read_u32(in);
    for(uint32_t i=0;i<count;i++) {
      const uint16_t name_len=read_u16(in);
      char ndim; in.read(&ndim,1); if(!in) throw std::runtime_error("Corrupt tensor header");
      std::string name(name_len,'\0'); in.read(name.data(),name_len);
      Tensor t; for(int d=0;d<static_cast<unsigned char>(ndim);d++) t.shape.push_back(read_u32(in));
      char dtype; in.read(&dtype,1); if(!in || dtype!=1) throw std::runtime_error("Unsupported tensor dtype");
      const uint64_t bytes=read_u64(in); if(bytes%4) throw std::runtime_error("Invalid tensor byte count");
      t.data.resize(bytes/4); in.read(reinterpret_cast<char*>(t.data.data()),bytes);
      if(!in) throw std::runtime_error("Truncated tensor payload");
      tensors.emplace(name,std::move(t));
    }
    require("embedding.weight",16000*128);
    require("output.weight",16000*256);
    require("output.bias",16000);
  }

  std::vector<int> generate(const std::vector<int>& prompt, int max_new,
                            float temperature, int top_k) const {
    if(prompt.empty()) return {};
    if(temperature <= 0.0f) throw std::runtime_error("temperature must be > 0");
    if(top_k < 1) top_k = 1;
    if(top_k > 16000) top_k = 16000;
    std::vector<float> h0(256,0.0f), h1(256,0.0f);
    for(int token:prompt) step(token,h0,h1);
    std::vector<int> generated;
    std::mt19937 rng(std::random_device{}());
    for(int n=0;n<max_new;n++) {
      const auto& ow=get("output.weight").data;
      const auto& ob=get("output.bias").data;
      std::vector<std::pair<float,int>> candidates;
      candidates.reserve(16000);
      for(int v=0;v<16000;v++) {
        if(v==0 || (v==3 && n<2)) continue; // Avoid PAD and premature empty answers.
        float score=ob[v]; const size_t base=static_cast<size_t>(v)*256;
        for(int j=0;j<256;j++) score += ow[base+j]*h1[j];
        candidates.emplace_back(score / temperature, v);
      }
      const int keep=std::min(top_k,static_cast<int>(candidates.size()));
      std::partial_sort(candidates.begin(),candidates.begin()+keep,candidates.end(),
        [](const auto& a,const auto& b){ return a.first>b.first; });
      candidates.resize(keep);
      const float max_score=candidates.front().first;
      std::vector<double> weights; weights.reserve(candidates.size());
      for(const auto& item:candidates) weights.push_back(std::exp(item.first-max_score));
      std::discrete_distribution<int> distribution(weights.begin(),weights.end());
      const int next=candidates[distribution(rng)].second;
      if(next==3) break;
      generated.push_back(next);
      step(next,h0,h1);
    }
    return generated;
  }

 private:
  std::unordered_map<std::string,Tensor> tensors;
  const Tensor& get(const std::string& n) const { auto it=tensors.find(n); if(it==tensors.end()) throw std::runtime_error("Missing tensor: "+n); return it->second; }
  void require(const std::string& n,size_t count) const { if(get(n).data.size()!=count) throw std::runtime_error("Wrong tensor size: "+n); }
  static float sigmoid(float x) { return 1.0f/(1.0f+std::exp(-x)); }
  void layer(const std::string& suffix,const std::vector<float>& x,std::vector<float>& h) const {
    const auto& wi=get("gru.weight_ih_"+suffix).data;
    const auto& wh=get("gru.weight_hh_"+suffix).data;
    const auto& bi=get("gru.bias_ih_"+suffix).data;
    const auto& bh=get("gru.bias_hh_"+suffix).data;
    const int input=static_cast<int>(x.size());
    float gates_i[768], gates_h[768];
    for(int g=0;g<768;g++) {
      float a=bi[g],b=bh[g];
      const size_t ib=static_cast<size_t>(g)*input;
      const size_t hb=static_cast<size_t>(g)*256;
      for(int j=0;j<input;j++) a += wi[ib+j]*x[j];
      for(int j=0;j<256;j++) b += wh[hb+j]*h[j];
      gates_i[g]=a; gates_h[g]=b;
    }
    std::vector<float> next(256);
    for(int j=0;j<256;j++) {
      const float r=sigmoid(gates_i[j]+gates_h[j]);
      const float z=sigmoid(gates_i[256+j]+gates_h[256+j]);
      const float candidate=std::tanh(gates_i[512+j]+r*gates_h[512+j]);
      next[j]=(1.0f-z)*candidate+z*h[j];
    }
    h.swap(next);
  }
  void step(int token,std::vector<float>& h0,std::vector<float>& h1) const {
    if(token<0 || token>=16000) token=1;
    const auto& emb=get("embedding.weight").data;
    std::vector<float> x(128);
    std::copy_n(emb.begin()+static_cast<size_t>(token)*128,128,x.begin());
    layer("l0",x,h0);
    layer("l1",h0,h1);
  }
};

int main(int argc,char** argv) {
  try {
    if(argc<3) {
      std::cerr<<"Usage: joni-gru <tokenizer.model> <weights.bin> [max_new_tokens] [temperature] [top_k]\n";
      return 2;
    }
    int max_new=argc>3?std::stoi(argv[3]):40;
    float temperature=argc>4?std::stof(argv[4]):0.9f;
    int top_k=argc>5?std::stoi(argv[5]):30;
    sentencepiece::SentencePieceProcessor sp;
    auto status=sp.Load(argv[1]);
    if(!status.ok()) throw std::runtime_error("Tokenizer load failed: "+status.ToString());
    if(sp.GetPieceSize()!=16000) throw std::runtime_error("Tokenizer vocabulary must be 16000");
    Gru model(argv[2]);
    std::string input;
    std::cout<<"Joni GRU Epoch 2 (ARM64). Ketik /keluar untuk berhenti.\n";
    while(std::cout<<"Kamu: " && std::getline(std::cin,input)) {
      if(input=="/keluar") break;
      if(input.empty()) continue;
      std::vector<int> ids;
      status=sp.Encode(input,&ids);
      if(!status.ok()) { std::cerr<<"Tokenization failed: "<<status.ToString()<<"\n"; continue; }
      auto out=model.generate(ids,max_new,temperature,top_k);
      std::string answer;
      status=sp.Decode(out,&answer);
      if(!status.ok()) throw std::runtime_error("Decode failed: "+status.ToString());
      std::cout<<"Joni: "<<answer<<"\n";
    }
  } catch(const std::exception& e) {
    std::cerr<<"ERROR: "<<e.what()<<"\n";
    return 1;
  }
  return 0;
}
