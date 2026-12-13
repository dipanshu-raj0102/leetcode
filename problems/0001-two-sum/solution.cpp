class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        
      int n = nums.size();
      unordered_map<int, int> map;

      vector<int> result;

      for (int i = 0; i < n; i++)
      {
        auto it = map.find(nums[i]);
        if (it != map.end())
        {
          result.push_back(it -> second);
          result.push_back(i);
        }
        else{
          map.insert({target - nums[i], i});
        }
      }

      return result;
    }
};