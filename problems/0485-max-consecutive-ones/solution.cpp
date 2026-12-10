class Solution {
public:
    int findMaxConsecutiveOnes(vector<int>& nums) {
        
      int count = 0;
      int highest = 0;

      for (auto val : nums ) 
      {
        if (val == 1) count++;
        else 
        {
          if (count > highest) highest = count;
          count = 0;
        }
      }
      if (count > highest) highest = count;
      return highest;
    }
};