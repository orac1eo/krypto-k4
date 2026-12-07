#include <iostream>
#include <vector>
#include <map>
#include <unordered_map>
#include <string>
#include <chrono>
#include <stdexcept>
int main(int argc,char** argv) {
    try {
        int n,m;
        std::cin>>n>>m;
        std::vector<int> positions(m);
        for(auto& p:positions)std::cin>>p;
        std::vector<std::vector<int>> plain(n,std::vector<int>(m)),cipher=plain;
        for(auto& side:{&plain,&cipher})for(auto& row:*side)for(auto& x:row)std::cin>>x;
        if(!std::cin)throw std::runtime_error("Invalid input");
        int period;
        while(std::cin >> period) {
        if(period<1 || period>18) throw std::runtime_error("Invalid primer length");
        auto began=std::chrono::steady_clock::now();
        std::map<int,int> representatives;
        std::vector<std::pair<int,int>> comparisons;
        std::vector<int> delta,free;
        for(int j=0;j<m;++j){int phase=positions[j]%period;if(representatives.count(phase)){
            int i=representatives[phase];comparisons.emplace_back(i,j);delta.push_back((positions[j]/period-positions[i]/period)%26);
        }else representatives[phase]=j;}
        for(int phase=0;phase<period;++phase)if(!representatives.count(phase))free.push_back(phase);
        std::map<std::string,std::vector<int>> left;
        std::unordered_map<std::string,std::vector<int>> right;
        for(int a=0;a<n;++a){std::string p,c;for(auto [i,j]:comparisons){p.push_back((plain[a][j]-plain[a][i]+26)%26);c.push_back((cipher[a][j]-cipher[a][i]+26)%26);}left[p].push_back(a);right[c].push_back(a);}
        std::cout<<"{\"period\":"<<period<<",\"free_slots\":[";
        for(size_t i=0;i<free.size();++i){if(i)std::cout<<',';std::cout<<free[i];}
        std::cout<<"],\"drifts\":[";
        for(int d=0;d<26;++d){if(d)std::cout<<',';std::cout<<"{\"drift\":"<<d<<",\"groups\":[";bool comma=false;
            for(const auto& entry:left){std::string target=entry.first;for(size_t i=0;i<target.size();++i)target[i]=(static_cast<unsigned char>(target[i])+d*delta[i])%26;
                auto found=right.find(target);if(found==right.end())continue;if(comma)std::cout<<',';comma=true;
                std::cout<<"[";bool part=false;for(const auto* ids:std::vector<const std::vector<int>*>{&entry.second,&found->second}){if(part)std::cout<<',';part=true;std::cout<<'[';for(size_t i=0;i<ids->size();++i){if(i)std::cout<<',';std::cout<<(*ids)[i];}std::cout<<']';}std::cout<<']';
            }std::cout<<"]}";
        }
        std::cout<<"],\"native_seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()<<"}\n"<<std::flush;
        }
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
