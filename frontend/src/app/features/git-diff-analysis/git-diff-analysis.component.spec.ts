import { ComponentFixture, TestBed } from '@angular/core/testing';

import { GitDiffAnalysisComponent } from './git-diff-analysis.component';

describe('GitDiffAnalysisComponent', () => {
  let component: GitDiffAnalysisComponent;
  let fixture: ComponentFixture<GitDiffAnalysisComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [GitDiffAnalysisComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(GitDiffAnalysisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
