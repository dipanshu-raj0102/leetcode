class Solution {
public:
    vector<int> majorityElement(vector<int>& nums) {
        
      int n = nums.size();

      int candidate1 = nums[0];
      int candidate2 = nums[0];
      int count1 = 0;
      int count2 = 0;

      for (int val : nums)
      {
        if (val == candidate1)
        {
          count1++;
        }
        else if(val == candidate2)
        {
          count2++;
        }
        else if (count1 == 0)
        {
          candidate1 = val;
          count1 = 1;
        }
        else if (count2 == 0)
        {
          candidate2 = val;
          count2 = 1;
        }
        else{
          count1--;
          count2--;
        }
      }

      int major1 = 0;
      int major2 = 0;

      for(int val: nums)
      {
        if (val == candidate1)
        {
          major1++;
        }
        else if (val == candidate2)
        {
          major2++;
        }
      }

      int threshold = nums.size() / 3;
      vector<int> result;

      if (major1 > threshold)
      {
        result.push_back(candidate1);
      }
      if (candidate1 != candidate2 && major2 > threshold)
      {
        result.push_back(candidate2);
      }

      return result;
    }
};