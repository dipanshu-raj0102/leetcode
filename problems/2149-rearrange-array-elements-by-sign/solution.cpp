class Solution {
public:
    vector<int> rearrangeArray(vector<int>& nums) {
        
      vector<int> result (nums.size());

      int pos = 0;
      int neg = 1;

      for(int val : nums)
      {
        if (val > 0) 
        {
          result[pos] = val;
          pos = pos + 2;
        }
        else {
          result[neg] = val;
          neg = neg + 2;
        }
      }
      return result;
    }
};