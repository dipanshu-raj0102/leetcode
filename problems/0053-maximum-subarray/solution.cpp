class Solution {
public:
    int maxSubArray(vector<int>& nums) {
        
      int n = nums.size();
      long long maxsum = nums[0];
      long long currentsum = nums[0];

      for (int i = 1; i < n; i++)
      {
        currentsum = max((long long) nums[i], currentsum + nums[i]);

        if (currentsum > maxsum)
        {
          maxsum = currentsum;
        }
      }
      return maxsum;
    }
};