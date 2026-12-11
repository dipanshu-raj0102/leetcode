class Solution {
public:
    int removeDuplicates(vector<int>& nums) {
        
      int n = nums.size();
      int pos = 0;
      for(int i = 0; i < n; i++)
      {
        if (nums[pos] != nums[i])
        {
          nums[++pos] = nums[i];
        }
      }
      return pos+1;
    }
};