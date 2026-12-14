class Solution {
public:
    vector<vector<int>> threeSum(vector<int>& nums) {
        
      sort(nums.begin(), nums.end());

      int n = nums.size();
      vector<vector<int>> result;

      for (int i = 0; i < n - 2; i++)
      {
        if (nums[i] > 0) break;
        if (i > 0 && nums[i] == nums[i - 1]) continue;

        int left = i + 1;
        int right = n - 1;
        while (left < right)
        {
          long long sum = (0LL + nums[i] + nums[left] + nums[right]); 
          if (sum == 0)
          {
            vector<int>rs = {nums[i], nums[left], nums[right]};
            left++;
            right--;

            while (left < right && nums[left] == nums[left - 1])
            {
              left++;
            }
            while (left < right && nums[right] == nums[right + 1])
            {
              right--;
            }

            result.push_back(rs);
          }
          else if (sum < 0)
          {
            left++;
          }
          else{
            right--;
          }
        }
      }
      return result;
    }
};